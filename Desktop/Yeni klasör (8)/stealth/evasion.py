"""
God-Mode AI Red Team Agent — Stealth & Evasion Engine
=====================================================
Skan profillərini (stealth/normal/aggressive) idarə edir.
IDS/IPS-dən yayınmaq üçün Nmap flag-ları, gecikmələr və s.
"""

import logging
from typing import Dict, List

from memory.models import AggressionProfile

logger = logging.getLogger("redteam.stealth")

# Profil əsaslı Nmap parametrləri
NMAP_PROFILES: Dict[AggressionProfile, Dict] = {
    AggressionProfile.STEALTH: {
        "timing": "-T1",
        "flags": ["-sS", "-f", "--data-length", "24", "--randomize-hosts"],
        "description": "Çox yavaş, fragment paketlər, randomize — IDS-dən yayınma",
        "delay_between_scans": 5.0,
    },
    AggressionProfile.NORMAL: {
        "timing": "-T3",
        "flags": ["-sV", "--open"],
        "description": "Standart sürət, versiya aşkarlama",
        "delay_between_scans": 1.0,
    },
    AggressionProfile.AGGRESSIVE: {
        "timing": "-T4",
        "flags": ["-A", "-sV", "-sC", "--open"],
        "description": "Maksimum sürət, OS + versiya + script skan",
        "delay_between_scans": 0.0,
    },
}

# Profil əsaslı Nuclei parametrləri
NUCLEI_PROFILES: Dict[AggressionProfile, Dict] = {
    AggressionProfile.STEALTH: {
        "rate_limit": ["-rl", "10"],
        "concurrency": ["-c", "2"],
    },
    AggressionProfile.NORMAL: {
        "rate_limit": ["-rl", "50"],
        "concurrency": ["-c", "10"],
    },
    AggressionProfile.AGGRESSIVE: {
        "rate_limit": ["-rl", "150"],
        "concurrency": ["-c", "25"],
    },
}

# Profil əsaslı Hydra parametrləri
HYDRA_PROFILES: Dict[AggressionProfile, Dict] = {
    AggressionProfile.STEALTH: {"tasks": ["-t", "2"], "wait": ["-W", "5"]},
    AggressionProfile.NORMAL: {"tasks": ["-t", "8"], "wait": ["-W", "2"]},
    AggressionProfile.AGGRESSIVE: {"tasks": ["-t", "16"], "wait": ["-W", "0"]},
}


class EvasionEngine:
    """Skan profilini idarə edən sinif."""

    def __init__(self, profile: AggressionProfile = AggressionProfile.NORMAL):
        self.profile = profile
        logger.info(f"Evasion profili: {profile.value}")

    def get_nmap_args(self, target: str, ports: str = None) -> List[str]:
        """Profilə uyğun Nmap argumentlərini qur."""
        cfg = NMAP_PROFILES[self.profile]
        args = [cfg["timing"]] + cfg["flags"]
        if ports:
            args.extend(["-p", ports])
        args.append(target)
        return args

    def get_nuclei_args(self, target: str) -> List[str]:
        """Profilə uyğun Nuclei argumentlərini qur."""
        cfg = NUCLEI_PROFILES[self.profile]
        args = ["-u", target, "-jsonl"]
        args.extend(cfg["rate_limit"])
        args.extend(cfg["concurrency"])
        return args

    def get_hydra_args(self, target: str, service: str, user_list: str = None, pass_list: str = None) -> List[str]:
        """Profilə uyğun Hydra argumentlərini qur."""
        cfg = HYDRA_PROFILES[self.profile]
        args = []
        args.extend(cfg["tasks"])
        args.extend(cfg["wait"])
        if user_list:
            args.extend(["-L", user_list])
        else:
            args.extend(["-l", "admin"])
        if pass_list:
            args.extend(["-P", pass_list])
        else:
            args.extend(["-P", "/usr/share/seclists/Passwords/Common-Credentials/top-50.txt"])
        args.extend([target, service])
        return args

    def get_delay(self) -> float:
        """Skanlar arası gecikmə (saniyə)."""
        return NMAP_PROFILES[self.profile]["delay_between_scans"]

    def switch_profile(self, new_profile: AggressionProfile) -> None:
        """Profili dəyiş (məs: IDS aşkarladıqda stealth-ə keç)."""
        old = self.profile
        self.profile = new_profile
        logger.warning(f"Profil dəyişdirildi: {old.value} → {new_profile.value}")
