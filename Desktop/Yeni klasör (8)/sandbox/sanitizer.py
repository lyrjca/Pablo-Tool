"""
God-Mode AI Red Team Agent — Command Sanitizer
===============================================
AI-nin göndərdiyi komandaları Command Injection-a qarşı təmizləyir.
Yalnız icazə verilmiş simvollar, alət adları və parametrlər keçir.
"""

import re
import logging
from typing import List, Optional

logger = logging.getLogger("redteam.sanitizer")

# İcazə verilmiş alət adları (whitelist)
ALLOWED_TOOLS = {
    "nmap", "nuclei", "sqlmap", "hydra", "whatweb", "nikto",
    "gobuster", "dirb", "curl", "wget", "whois", "dig",
    "netcat", "nc", "cat", "grep", "head", "tail", "jq",
}

# Təhlükəli shell operatorları
DANGEROUS_PATTERNS = [
    r"[;&|`$]",       # Shell chaining / command substitution
    r"\$\(",          # Command substitution $(...)
    r">\s*/",         # File overwrite redirect
    r">>\s*/",        # File append redirect
    r"\brm\b",        # rm əmri
    r"\bmkfs\b",      # Disk format
    r"\bdd\b",        # Raw disk write
    r"\bchmod\b",     # Permission change
    r"\bchown\b",     # Ownership change
    r"\breboot\b",    # System reboot
    r"\bshutdown\b",  # System shutdown
    r"\bsudo\b",      # Privilege escalation
    r"\bsu\b",        # Switch user
    r"/etc/shadow",   # Shadow file yazma cəhdi
    r"2>&1\s*\|",     # Stderr redirect trick
]

# IP/hostname üçün icazə verilmiş simvollar
TARGET_PATTERN = re.compile(r"^[a-zA-Z0-9.\-:/\[\]]+$")

# Ümumi argument pattern (hərflər, rəqəmlər, bəzi xüsusi simvollar)
SAFE_ARG_PATTERN = re.compile(r"^[a-zA-Z0-9.\-_/:=,@%\s\[\]{}\"']+$")


class SanitizationError(Exception):
    """Sanitarizasiya uğursuz olduqda atılan xəta."""
    pass


def sanitize_target(target: str) -> str:
    """
    Hədəf IP/hostname-i yoxla.
    Yalnız hərflər, rəqəmlər, nöqtə, tire və iki nöqtə icazəlidir.
    """
    target = target.strip()
    if not target:
        raise SanitizationError("Hədəf boş ola bilməz")
    if len(target) > 253:  # DNS max length
        raise SanitizationError(f"Hədəf çox uzundur: {len(target)} simvol")
    if not TARGET_PATTERN.match(target):
        raise SanitizationError(f"Keçərsiz hədəf formatı: {target}")
    return target


def sanitize_command(tool_name: str, args: List[str]) -> List[str]:
    """
    Tam komanda sətirini yoxla və təmizlə.
    1. Alət adı whitelist-dədir?
    2. Argumentlərdə təhlükəli pattern var?
    3. Hər argument təhlükəsizdir?
    
    Returns: Təhlükəsiz argument siyahısı (shell=False ilə istifadə üçün)
    """
    # 1. Alət adını yoxla
    if tool_name not in ALLOWED_TOOLS:
        raise SanitizationError(f"İcazəsiz alət: '{tool_name}'. İcazəli alətlər: {ALLOWED_TOOLS}")

    safe_args = [tool_name]

    for i, arg in enumerate(args):
        arg = str(arg).strip()
        if not arg:
            continue

        # 2. Təhlükəli pattern yoxlaması
        for pattern in DANGEROUS_PATTERNS:
            # Hydra/credential alətlərində parol argumentləri xüsusi simvol
            # ehtiva edə bilər — bunlara icazə ver
            if pattern == r"[;&|`$]" and i > 0 and str(args[i-1]).strip() in ("-p", "-P", "-l", "-L", "--password"):
                continue
            if re.search(pattern, arg):
                raise SanitizationError(
                    f"Təhlükəli pattern aşkarlandı: '{arg}' — Pattern: {pattern}"
                )

        # 3. Uzunluq limiti
        if len(arg) > 1024:
            raise SanitizationError(f"Argument çox uzundur: {len(arg)} simvol")

        safe_args.append(arg)

    logger.debug(f"Sanitized command: {safe_args}")
    return safe_args


def sanitize_port_range(ports: str) -> str:
    """Port aralığını yoxla (məs: '80', '1-1000', '22,80,443')."""
    ports = ports.strip()
    if not re.match(r"^[0-9,\-]+$", ports):
        raise SanitizationError(f"Keçərsiz port formatı: {ports}")
    # Hər portu yoxla
    for part in ports.replace("-", ",").split(","):
        part = part.strip()
        if part and (int(part) < 0 or int(part) > 65535):
            raise SanitizationError(f"Port aralıqdan kənardır: {part}")
    return ports


def build_safe_docker_exec(container_name: str, command_args: List[str]) -> List[str]:
    """
    Docker exec əmrini təhlükəsiz formada qur.
    Shell=False ilə istifadə ediləcək, ona görə shell injection mümkün deyil.
    """
    return ["docker", "exec", container_name] + command_args
