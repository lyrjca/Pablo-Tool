"""
God-Mode AI Red Team Agent — Recon Sub-Agent
=============================================
Kəşfiyyat fazasını idarə edir:
- Port skanı (Nmap)
- Texnologiya fingerprinting (WhatWeb)
- Banner grabbing (curl)
"""

import logging
from typing import Any, Dict, List, Tuple

from memory.database import AgentDatabase
from sandbox.docker_manager import DockerManager
from sandbox.output_parser import auto_parse
from stealth.evasion import EvasionEngine

logger = logging.getLogger("redteam.agents.recon")


class ReconAgent:
    """Kəşfiyyat sub-agenti — hədəfin səthi haqqında məlumat toplayır."""

    def __init__(self, docker: DockerManager, db: AgentDatabase, evasion: EvasionEngine):
        self.docker = docker
        self.db = db
        self.evasion = evasion

    async def run_nmap_scan(self, target: str, ports: str = None) -> Dict[str, Any]:
        """Nmap skanını icra et və nəticələri bazaya yaz."""
        args = self.evasion.get_nmap_args(target, ports)
        logger.info(f"Nmap skanı başladı: nmap {' '.join(args)}")

        code, output = await self.docker.exec_tool("nmap", args)
        parsed = auto_parse("nmap", output)

        # Nəticələri bazaya yaz
        if isinstance(parsed, dict) and parsed.get("host_status") == "up":
            target_id = await self.db.add_target(target)

            if parsed.get("os_guess"):
                await self.db.update_target_os(target_id, parsed["os_guess"])

            for port_info in parsed.get("ports", []):
                await self.db.add_service(
                    target_id=target_id,
                    port=port_info["port"],
                    protocol=port_info["protocol"],
                    service_name=port_info["service"],
                    version=port_info.get("version", ""),
                )

            await self.db.update_target_status(target_id, "scanning")

        return {"raw": output, "parsed": parsed}

    async def run_whatweb(self, target_url: str) -> Dict[str, Any]:
        """WhatWeb ilə texnologiya stack-ini müəyyən et."""
        args = [target_url, "-v"]
        logger.info(f"WhatWeb skanı: {target_url}")
        code, output = await self.docker.exec_tool("whatweb", args)
        parsed = auto_parse("whatweb", output)
        return {"raw": output, "parsed": parsed}

    async def run_banner_grab(self, target: str, port: int) -> Dict[str, Any]:
        """curl ilə HTTP banner/headers-i al."""
        code, output = await self.docker.exec_tool(
            "curl", ["-sI", f"http://{target}:{port}", "--max-time", "10"]
        )
        parsed = auto_parse("curl", output)
        return {"raw": output, "parsed": parsed}

    async def get_recon_summary(self, target_id: int) -> str:
        """Kəşfiyyat fazasının xülasəsi (AI konteksti üçün)."""
        services = await self.db.get_services_for_target(target_id)
        if not services:
            return "Hələ heç bir xidmət tapılmayıb."
        lines = [f"Tapılan {len(services)} xidmət:"]
        for s in services:
            lines.append(f"  - Port {s.port}/{s.protocol}: {s.service_name or '?'} {s.version or ''}")
        return "\n".join(lines)
