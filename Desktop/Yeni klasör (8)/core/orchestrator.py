"""
God-Mode AI Red Team Agent — Orchestrator
==========================================
Baş Komandan: Bütün sub-agentləri, yaddaşı, sandbox-u koordinasiya edir.
ReAct dövrünü idarə edir: Think → Act → Observe → Reflect → Repeat
"""

import asyncio
import json
import logging
import os
from datetime import datetime
from typing import Any, Dict, Optional

from core.react_engine import ReActEngine
from core.state_machine import StateMachine
from core.prompts import REPORT_PROMPT
from core.llm_provider import LLMProviderFactory, FallbackChain
from memory.database import AgentDatabase
from memory.models import AgentPhase, AggressionProfile
from sandbox.docker_manager import DockerManager
from sandbox.output_parser import auto_parse, parse_generic_output
from stealth.evasion import EvasionEngine
from credentials.vault import CredentialVault
from plugins.registry import PluginRegistry
from agents.recon_agent import ReconAgent
from agents.exploit_agent import ExploitAgent
from agents.post_exploit_agent import PostExploitAgent

logger = logging.getLogger("redteam.orchestrator")


def _resolve_env(val: str) -> str:
    """${ENV_VAR} formatını həll et."""
    if isinstance(val, str) and val.startswith("${") and val.endswith("}"):
        return os.getenv(val[2:-1], "")
    return val or ""


class Orchestrator:
    """
    Tam avtonom Red Team agentinin baş idarəçisi.
    Bir IP/domain verilir, qalanını özü edir.
    """

    def __init__(self, config: dict):
        self.config = config
        self.target: str = ""
        self.max_steps: int = config.get("agent", {}).get("max_steps", 30)
        self.step_count: int = 0
        self.scan_start: Optional[datetime] = None

        # Profile
        profile_name = config.get("agent", {}).get("aggression_profile", "normal")
        self.profile = AggressionProfile(profile_name)

        # LLM Provider seçimi (Multi-Provider dəstəyi)
        llm_cfg = config.get("llm", {})
        provider_name = llm_cfg.get("provider", "groq")
        temperature = llm_cfg.get("temperature", 0.2)
        max_tokens = llm_cfg.get("max_tokens", 4096)
        timeout = llm_cfg.get("timeout", 60)

        if provider_name == "fallback":
            # Fallback zənciri — birincisi uğursuz olarsa növbətiyə keçir
            chain_cfg = llm_cfg.get("fallback_chain", [])
            providers = []
            for p_cfg in chain_cfg:
                p_name = p_cfg.get("provider", "groq")
                p_detail = llm_cfg.get(p_name, {})
                api_key = _resolve_env(p_detail.get("api_key", ""))
                model = p_cfg.get("model") or p_detail.get("model", "")
                if api_key:
                    providers.append(LLMProviderFactory.create(
                        p_name, api_key=api_key, model=model,
                        temperature=temperature, max_tokens=max_tokens, timeout=timeout,
                    ))
            if not providers:
                raise ValueError("Fallback zəncirində heç bir provider konfiqurasiya edilməyib!")
            llm_provider = FallbackChain(providers)
        else:
            # Tək provider
            p_detail = llm_cfg.get(provider_name, {})
            api_key = _resolve_env(p_detail.get("api_key", ""))
            model = p_detail.get("model", "")
            llm_provider = LLMProviderFactory.create(
                provider_name, api_key=api_key, model=model,
                temperature=temperature, max_tokens=max_tokens, timeout=timeout,
            )

        self.brain = ReActEngine(provider=llm_provider)

        docker_cfg = config.get("docker", {})
        self.docker = DockerManager(
            image=docker_cfg.get("image", "kalilinux/kali-rolling"),
            container_name=docker_cfg.get("container_name", "redteam_sandbox"),
            results_dir=docker_cfg.get("volumes", {}).get("results", "./results"),
        )

        self.db: Optional[AgentDatabase] = None
        self.state = StateMachine()
        self.evasion = EvasionEngine(self.profile)
        self.vault: Optional[CredentialVault] = None
        self.plugins = PluginRegistry()

        # Sub-agents (DB bağlandıqdan sonra init edilir)
        self.recon: Optional[ReconAgent] = None
        self.exploit: Optional[ExploitAgent] = None
        self.post_exploit: Optional[PostExploitAgent] = None

        # WebSocket callback (Dashboard üçün)
        self._ws_callback = None

    def set_ws_callback(self, callback):
        """Dashboard WebSocket callback-ini təyin et."""
        self._ws_callback = callback

    async def _emit(self, event_type: str, data: dict):
        """Dashboard-a hadisə göndər."""
        if self._ws_callback:
            await self._ws_callback({
                "event_type": event_type,
                "timestamp": datetime.now().isoformat(),
                "data": data,
            })

    # ------------------------------------------
    # ANA İŞƏ SALMA
    # ------------------------------------------

    async def run(self, target: str) -> dict:
        """
        Tam avtonom skanı başlat.
        Args: target — IP ünvanı və ya domain
        Returns: Skan xülasəsi
        """
        self.target = target
        self.scan_start = datetime.now()
        logger.info(f"{'='*60}")
        logger.info(f"🎯 HƏDƏF: {target}")
        logger.info(f"⚡ PROFİL: {self.profile.value}")
        logger.info(f"🔄 MAX ADDIM: {self.max_steps}")
        logger.info(f"{'='*60}")

        # Verilənlər bazasını aç
        self.db = AgentDatabase("agent_brain.db")
        await self.db.connect()
        self.vault = CredentialVault(self.db)

        # Sub-agents init
        self.recon = ReconAgent(self.docker, self.db, self.evasion)
        self.exploit = ExploitAgent(self.docker, self.db, self.evasion, self.vault)
        self.post_exploit = PostExploitAgent(self.docker, self.db, self.vault)

        # Plugins yüklə
        self.plugins.load_all()

        # Docker sandbox hazırla
        if not await self.docker.is_docker_available():
            logger.error("Docker daemon işləmir! Əvvəlcə Docker-i başladın.")
            return {"error": "Docker not available"}

        logger.info("🐳 Docker sandbox hazırlanır...")
        await self._emit("phase_change", {"phase": "setup", "message": "Docker sandbox hazırlanır"})
        if not await self.docker.ensure_ready():
            logger.error("Docker sandbox yaradıla bilmədi!")
            return {"error": "Docker sandbox failed"}

        # Hədəfi bazaya əlavə et
        await self.db.add_target(target)
        await self._emit("phase_change", {"phase": "recon", "message": f"Skan başladı: {target}"})

        # ============ ANA REACT DÖVRÜ ============
        try:
            while self.step_count < self.max_steps and not self.state.is_finished():
                self.step_count += 1
                logger.info(f"\n{'─'*40}")
                logger.info(f"📍 ADDIM {self.step_count}/{self.max_steps} | Faza: {self.state.current_phase.value}")
                logger.info(f"{'─'*40}")

                # 1. DÜŞÜNCƏ (Think)
                thought = await self._think()
                if not thought:
                    logger.warning("AI düşüncə qaytara bilmədi, davam edir...")
                    continue

                logger.info(f"💭 Düşüncə: {thought.thought[:100]}...")
                logger.info(f"🔧 Alət: {thought.action.tool} → {thought.action.target}")
                await self._emit("step", {
                    "step": self.step_count,
                    "thought": thought.thought,
                    "tool": thought.action.tool,
                    "target": thought.action.target,
                    "phase": thought.phase.value,
                    "confidence": thought.confidence,
                })

                # 2. HƏRƏKƏT (Act)
                if thought.action.tool == "finish":
                    logger.info("🏁 Agent bitirdi — hesabat hazırlanır")
                    self.state.force_transition(AgentPhase.REPORTING)
                    break

                observation = await self._act(thought.action.tool, thought.action.target, thought.action.arguments)

                # 3. MÜŞAHIDƏ və QEYD (Observe & Log)
                step_id = await self.db.log_step(
                    step_number=self.step_count,
                    phase=self.state.current_phase.value,
                    thought=thought.thought,
                    action_tool=thought.action.tool,
                    action_args={"target": thought.action.target, **thought.action.arguments},
                    observation=observation[:2000] if observation else "",
                )

                # 4. REFLEKSİYA (Reflect)
                reflection = await self.brain.reflect(observation[:3000] if observation else "Heç bir çıxış yoxdur")
                if reflection:
                    logger.info(f"🪞 Refleksiya: uğurlu={reflection.was_successful}, tapıntılar={len(reflection.key_findings)}")
                    await self.db.update_step_observation(step_id, observation[:2000], json.dumps({
                        "was_successful": reflection.was_successful,
                        "key_findings": reflection.key_findings[:5],
                        "should_pivot": reflection.should_pivot,
                    }, ensure_ascii=False))

                    # Faza keçidi
                    if reflection.next_phase != self.state.current_phase:
                        if self.state.can_transition(reflection.next_phase):
                            self.state.transition(reflection.next_phase)
                        else:
                            self.state.force_transition(reflection.next_phase)
                        await self._emit("phase_change", {"phase": reflection.next_phase.value})

                # Gecikmə
                delay = self.evasion.get_delay()
                if delay > 0:
                    await asyncio.sleep(delay)

        except KeyboardInterrupt:
            logger.info("⛔ İstifadəçi tərəfindən dayandırıldı")
        except Exception as e:
            logger.error(f"Kritik xəta: {e}", exc_info=True)

        # ============ NƏTİCƏ ============
        summary = await self.db.get_scan_summary()
        summary["scan_duration"] = str(datetime.now() - self.scan_start)
        summary["total_steps_executed"] = self.step_count

        logger.info(f"\n{'='*60}")
        logger.info(f"✅ SKAN TAMAMLANDI")
        logger.info(f"   Müddət: {summary['scan_duration']}")
        logger.info(f"   Addımlar: {summary['total_steps_executed']}")
        logger.info(f"   Xidmətlər: {summary['total_services']}")
        logger.info(f"   Zəifliklər: {summary['total_vulnerabilities']}")
        logger.info(f"   Təsdiqlənmiş: {summary['verified_vulnerabilities']}")
        logger.info(f"   Credential-lar: {summary['credentials_found']}")
        logger.info(f"{'='*60}")

        await self._emit("complete", summary)

        # Təmizlik
        await self.brain.close()
        await self.db.close()

        return summary

    # ------------------------------------------
    # DÜŞÜNCƏLƏRİN İDARƏSİ
    # ------------------------------------------

    async def _think(self):
        """AI-dən növbəti addımı sor."""
        # Yaddaşdan kontekst topla
        target_model = await self.db.get_target_by_ip(self.target)
        knowledge = "Hədəf hələ skan edilməyib."
        if target_model:
            services = await self.db.get_services_for_target(target_model.id)
            vulns = await self.db.get_all_vulnerabilities()
            knowledge_parts = []
            if target_model.os_guess:
                knowledge_parts.append(f"OS: {target_model.os_guess}")
            if services:
                knowledge_parts.append(f"Açıq portlar ({len(services)}):")
                for s in services:
                    knowledge_parts.append(f"  {s.port}/{s.protocol}: {s.service_name or '?'} {s.version or ''}")
            if vulns:
                knowledge_parts.append(f"Tapılan zəifliklər ({len(vulns)}):")
                for v in vulns:
                    status = "✓ verified" if v.verified else "? unverified"
                    knowledge_parts.append(f"  [{status}] {v.title} (CVSS: {v.cvss_score})")
            knowledge = "\n".join(knowledge_parts) if knowledge_parts else knowledge

        # Son addımlar
        recent_steps = await self.db.get_last_n_steps(5)
        history_lines = []
        for s in recent_steps:
            history_lines.append(f"  Step {s.step_number}: [{s.phase}] {s.action_tool} → {s.observation[:80] if s.observation else 'no output'}...")
        action_history = "\n".join(history_lines) if history_lines else "Hələ heç bir addım atılmayıb."

        # Credentials
        creds_text = "Hələ credential tapılmayıb."
        if target_model:
            creds_text = await self.vault.get_all_for_prompt(target_model.id)

        return await self.brain.think(
            target=self.target,
            phase=self.state.current_phase,
            step_number=self.step_count,
            max_steps=self.max_steps,
            profile=self.profile.value,
            knowledge_summary=knowledge,
            action_history=action_history,
            available_tools=self.plugins.get_tools_for_prompt(),
            credentials=creds_text,
        )

    # ------------------------------------------
    # HƏRƏKƏTLƏRİN İCRASI
    # ------------------------------------------

    async def _act(self, tool: str, target: str, arguments: dict) -> str:
        """AI-nin seçdiyi aləti icra et."""
        try:
            # Xüsusi alətlər (Docker-dən kənar)
            if tool == "verify_http":
                result = await self.exploit.verify_http_vuln(target)
                return json.dumps(result, ensure_ascii=False)

            # Plugin registry-dən əmr qur
            plugin = self.plugins.get_tool(tool)
            if plugin:
                params = {"target": target, **arguments}
                cmd_parts = self.plugins.build_command(tool, params)
                if cmd_parts:
                    # cmd_parts[0] alət adı, qalanı argumentlər
                    tool_name = cmd_parts[0]
                    tool_args = cmd_parts[1:]
                    code, output = await self.docker.exec_tool(tool_name, tool_args)
                    return output if output else f"Alət {tool} boş çıxış verdi (exit code: {code})"

            # Tanınmayan alət — birbaşa docker exec
            logger.warning(f"Plugin tapılmadı: {tool}, birbaşa icra edilir")
            code, output = await self.docker.exec_tool(tool, [target] + [f"{k}={v}" for k, v in arguments.items()])
            return output if output else f"Exit code: {code}"

        except Exception as e:
            error_msg = f"Alət icra xətası ({tool}): {str(e)}"
            logger.error(error_msg)
            return error_msg
