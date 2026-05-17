"""
God-Mode AI Red Team Agent — MITRE ATT&CK Mapper
=================================================
Hər tapıntını MITRE ATT&CK Tactic/Technique-ə xəritələyir.
"""

# MITRE ATT&CK Tactic ID → Ad
TACTICS = {
    "TA0043": "Reconnaissance",
    "TA0042": "Resource Development",
    "TA0001": "Initial Access",
    "TA0002": "Execution",
    "TA0003": "Persistence",
    "TA0004": "Privilege Escalation",
    "TA0005": "Defense Evasion",
    "TA0006": "Credential Access",
    "TA0007": "Discovery",
    "TA0008": "Lateral Movement",
    "TA0009": "Collection",
    "TA0011": "Command and Control",
    "TA0010": "Exfiltration",
    "TA0040": "Impact",
}

# Ümumi Technique ID → (Ad, Tactic)
TECHNIQUES = {
    "T1046": ("Network Service Discovery", "TA0007"),
    "T1595": ("Active Scanning", "TA0043"),
    "T1595.001": ("Scanning IP Blocks", "TA0043"),
    "T1595.002": ("Vulnerability Scanning", "TA0043"),
    "T1595.003": ("Wordlist Scanning", "TA0043"),
    "T1592.004": ("Client Configurations", "TA0043"),
    "T1190": ("Exploit Public-Facing Application", "TA0001"),
    "T1110": ("Brute Force", "TA0006"),
    "T1110.001": ("Password Guessing", "TA0006"),
    "T1110.003": ("Password Spraying", "TA0006"),
    "T1078": ("Valid Accounts", "TA0001"),
    "T1078.001": ("Default Accounts", "TA0001"),
    "T1021": ("Remote Services", "TA0008"),
    "T1021.004": ("SSH", "TA0008"),
    "T1087": ("Account Discovery", "TA0007"),
    "T1082": ("System Information Discovery", "TA0007"),
    "T1083": ("File and Directory Discovery", "TA0007"),
    "T1505.003": ("Web Shell", "TA0003"),
    "T1059": ("Command and Scripting Interpreter", "TA0002"),
}


def get_tactic_name(tactic_id: str) -> str:
    """Tactic ID-dən ad al."""
    return TACTICS.get(tactic_id, "Unknown Tactic")


def get_technique_info(technique_id: str) -> dict:
    """Technique haqqında tam məlumat."""
    if technique_id in TECHNIQUES:
        name, tactic_id = TECHNIQUES[technique_id]
        return {
            "technique_id": technique_id,
            "technique_name": name,
            "tactic_id": tactic_id,
            "tactic_name": TACTICS.get(tactic_id, "Unknown"),
        }
    return {
        "technique_id": technique_id,
        "technique_name": "Unknown Technique",
        "tactic_id": "N/A",
        "tactic_name": "N/A",
    }


def generate_attack_heatmap(techniques_used: list) -> str:
    """İstifadə edilən Tactic-lərin heatmap-ını yarad (text formatında)."""
    tactic_counts = {}
    for tech_id in techniques_used:
        info = get_technique_info(tech_id)
        tid = info["tactic_id"]
        tactic_counts[tid] = tactic_counts.get(tid, 0) + 1

    lines = ["## MITRE ATT&CK Heatmap", ""]
    for tactic_id, name in TACTICS.items():
        count = tactic_counts.get(tactic_id, 0)
        bar = "█" * count + "░" * (5 - min(count, 5))
        marker = f" ← ({count} technique)" if count > 0 else ""
        lines.append(f"| {tactic_id} | {name:<30} | {bar} |{marker}")

    return "\n".join(lines)
