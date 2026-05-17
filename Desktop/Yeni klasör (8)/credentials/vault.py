"""
God-Mode AI Red Team Agent — Credential Vault
==============================================
Tapılan parolları saxlayır, başqa servislərə qarşı
cross-service reuse (yenidən istifadə) sınaqları edir.
"""

import logging
from typing import List, Optional

from memory.database import AgentDatabase
from memory.models import CredentialModel

logger = logging.getLogger("redteam.vault")

# Credential reuse üçün ümumi servis cütləri
REUSE_MATRIX = {
    "ssh": ["ftp", "mysql", "postgresql", "smb", "rdp", "telnet"],
    "ftp": ["ssh", "mysql", "smb"],
    "mysql": ["ssh", "ftp", "postgresql"],
    "rdp": ["ssh", "smb", "winrm"],
    "smb": ["rdp", "ssh", "winrm"],
    "http": ["ssh", "ftp"],
}


class CredentialVault:
    """Tapılan credential-ları idarə edir və yenidən istifadə ssenariləri təklif edir."""

    def __init__(self, db: AgentDatabase):
        self.db = db

    async def store(self, target_id: int, service: str, username: str, password: str, source: str) -> int:
        """Yeni credential saxla."""
        cred = CredentialModel(
            target_id=target_id,
            service=service,
            username=username,
            password=password,
            source=source,
        )
        cred_id = await self.db.add_credential(cred)
        if cred_id > 0:
            logger.info(f"💰 Credential tapıldı: {username}:{password} @ {service}")
        return cred_id

    async def get_reuse_suggestions(self, target_id: int) -> List[dict]:
        """
        Hədəf üçün credential reuse təklifləri.
        Qaytarır: [{"credential": CredentialModel, "try_on": ["ftp", "mysql"]}]
        """
        creds = await self.db.get_credentials_for_target(target_id)
        services = await self.db.get_services_for_target(target_id)
        available_services = {s.service_name for s in services if s.service_name}

        suggestions = []
        for cred in creds:
            potential = REUSE_MATRIX.get(cred.service, [])
            try_on = [s for s in potential if s in available_services and s != cred.service]
            if try_on:
                suggestions.append({
                    "credential": cred,
                    "try_on": try_on,
                })
        return suggestions

    async def get_all_for_prompt(self, target_id: int) -> str:
        """AI prompt-una daxil ediləcək credential xülasəsi."""
        creds = await self.db.get_credentials_for_target(target_id)
        if not creds:
            return "Hələlik heç bir credential tapılmayıb."
        lines = ["Tapılan Credential-lar:"]
        for c in creds:
            lines.append(f"  - {c.username}:{c.password} @ {c.service} (mənbə: {c.source})")
        return "\n".join(lines)
