"""
God-Mode AI Red Team Agent — ReAct Engine (Multi-Provider)
==========================================================
Agentin əsas düşüncə-hərəkət dövrü:
  Think → Act → Observe → Reflect → Repeat
Dəstəklənən providerlər: Groq, OpenRouter, Gemini, Cerebras + Fallback Chain
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional

from pydantic import ValidationError

from core.prompts import SYSTEM_PROMPT, CONTEXT_TEMPLATE, REFLECTION_PROMPT
from core.llm_provider import BaseLLMProvider, LLMProviderFactory, FallbackChain
from memory.models import AgentThought, ReflectionResult, AgentPhase

logger = logging.getLogger("redteam.react")


class ReActEngine:
    """
    ReAct (Reason + Act) + Reflection dövrünü idarə edən sinif.
    İstənilən LLM provideri ilə işləyə bilir.
    """

    def __init__(self, provider: BaseLLMProvider = None, **kwargs):
        """
        Args:
            provider: Hazır LLM provider instance.
                      Əgər verilməsə, kwargs-dan yaradılır:
                      provider_name, api_key, model, temperature, max_tokens
        """
        if provider:
            self.provider = provider
        else:
            # Geriyə uyğunluq (backward compatibility)
            provider_name = kwargs.pop("provider_name", "groq")
            api_key = kwargs.pop("api_key", None)
            model = kwargs.pop("model", None)
            self.provider = LLMProviderFactory.create(
                provider_name, api_key=api_key, model=model,
                **{k: v for k, v in kwargs.items() if k in ("temperature", "max_tokens", "timeout", "max_retries")}
            )

        self._conversation: List[Dict[str, str]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        logger.info(f"ReAct Engine hazır: {self.provider.provider_name} / {self.provider.model}")

    async def close(self):
        await self.provider.close()

    # ------------------------------------------
    # ANA DÜŞÜNCƏ DÖVRÜ
    # ------------------------------------------

    async def think(
        self,
        target: str,
        phase: AgentPhase,
        step_number: int,
        max_steps: int,
        profile: str,
        knowledge_summary: str,
        action_history: str,
        available_tools: str,
        credentials: str,
    ) -> Optional[AgentThought]:
        """AI-yə hazırkı konteksti göndər və növbəti hərəkəti al."""
        context = CONTEXT_TEMPLATE.format(
            target=target,
            phase=phase.value,
            step_number=step_number,
            max_steps=max_steps,
            profile=profile,
            knowledge_summary=knowledge_summary,
            action_history=action_history,
            available_tools=available_tools,
            credentials=credentials,
            history_count=min(step_number, 10),
        )
        raw_response = await self._call_llm(context)
        if not raw_response:
            return None
        return self._parse_thought(raw_response)

    async def reflect(self, observation: str) -> Optional[ReflectionResult]:
        """Alət çıxışını AI-yə göndər və refleksiya al."""
        prompt = REFLECTION_PROMPT.format(observation=observation[:3000])
        raw = await self._call_llm(prompt)
        if not raw:
            return None
        return self._parse_reflection(raw)

    async def generate_report_analysis(self, report_prompt: str) -> Optional[dict]:
        """Hesabat yaratmaq üçün AI-dən analiz al."""
        raw = await self._call_llm(report_prompt)
        if not raw:
            return None
        try:
            return json.loads(self._extract_json(raw))
        except json.JSONDecodeError:
            logger.error("Hesabat JSON parse xətası")
            return None

    # ------------------------------------------
    # LLM ÇAĞIRIŞI
    # ------------------------------------------

    async def _call_llm(self, user_message: str) -> Optional[str]:
        """Provider-ə mesaj göndər və cavab al."""
        messages = self._conversation + [{"role": "user", "content": user_message}]

        content = await self.provider.chat(messages, json_mode=True)

        if content:
            # Conversation-a əlavə et
            self._conversation.append({"role": "user", "content": user_message})
            self._conversation.append({"role": "assistant", "content": content})

            # Yaddaşı idarə et — çox uzun olmasın
            if len(self._conversation) > 20:
                self._conversation = [self._conversation[0]] + self._conversation[-10:]

        return content

    # ------------------------------------------
    # PARSE HELPERS
    # ------------------------------------------

    def _parse_thought(self, raw: str) -> Optional[AgentThought]:
        try:
            json_str = self._extract_json(raw)
            data = json.loads(json_str)
            return AgentThought(**data)
        except (json.JSONDecodeError, ValidationError) as e:
            logger.warning(f"AgentThought parse xətası: {e}")
            try:
                cleaned = raw.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.split("```")[1]
                    if cleaned.startswith("json"):
                        cleaned = cleaned[4:]
                data = json.loads(cleaned)
                return AgentThought(**data)
            except Exception:
                logger.error("AgentThought parse tam uğursuz oldu")
                return None

    def _parse_reflection(self, raw: str) -> Optional[ReflectionResult]:
        try:
            json_str = self._extract_json(raw)
            data = json.loads(json_str)
            return ReflectionResult(**data)
        except (json.JSONDecodeError, ValidationError):
            return ReflectionResult(
                was_successful=False,
                key_findings=[],
                next_phase=AgentPhase.RECON,
                should_pivot=False,
            )

    @staticmethod
    def _extract_json(text: str) -> str:
        text = text.strip()
        if "```json" in text:
            start = text.index("```json") + 7
            end = text.index("```", start)
            return text[start:end].strip()
        if "```" in text:
            start = text.index("```") + 3
            end = text.index("```", start)
            return text[start:end].strip()
        return text
