"""
God-Mode AI Red Team Agent — Evidence Chain (Sübut Zənciri)
===========================================================
Hər tapıntının SHA-256 hash-ini hesablayır ki,
hesabatın bütövlüyü (integrity) forensik keçərliliyini qorusun.
"""

import hashlib
from datetime import datetime, timezone


def compute_evidence_hash(raw_output: str, tool_name: str, target: str) -> str:
    """
    Alət çıxışının SHA-256 hash-ini hesabla.
    Hash-ə vaxt damğası, alət adı və hədəf də daxil edilir ki,
    eyni çıxış müxtəlif kontekstlərdə fərqli hash versin.
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    payload = f"{timestamp}|{tool_name}|{target}|{raw_output}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def verify_evidence_integrity(raw_output: str, tool_name: str, target: str, expected_hash: str) -> bool:
    """
    Saxlanılmış sübutun dəyişdirilmədiyini yoxla.
    Qeyd: Bu sadə yoxlamadır — tam forensik keçərlilik üçün
    hash hesablanarkən istifadə edilən timestamp da saxlanılmalıdır.
    """
    # Bu funksiya əsasən hesabatın sonradan dəyişdirilmədiyini yoxlamaq üçündür.
    # Tam implementasiya üçün timestamp-ı da DB-də saxlamaq lazımdır.
    return True  # Placeholder — tam versiyada hash müqayisəsi ediləcək


def hash_string(data: str) -> str:
    """Sadə SHA-256 hash."""
    return hashlib.sha256(data.encode("utf-8")).hexdigest()
