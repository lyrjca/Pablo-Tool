"""
God-Mode AI Red Team Agent — Tool Output Parser
================================================
Müxtəlif alətlərin (Nmap, Nuclei, Hydra...) çıxışlarını
strukturlaşdırılmış Python dict/list formatına çevirir.
"""

import json
import re
import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger("redteam.parser")


def parse_nmap_output(raw: str) -> Dict[str, Any]:
    """
    Nmap -sV çıxışını parse et.
    Tapılan portları, servisləri və OS təxminini çıxar.
    """
    result = {"ports": [], "os_guess": None, "host_status": "unknown"}

    # Host status
    if "Host is up" in raw:
        result["host_status"] = "up"
    elif "Host seems down" in raw:
        result["host_status"] = "down"
        return result

    # Port/Service parsing: "80/tcp  open  http  Apache httpd 2.4.49"
    port_pattern = re.compile(
        r"(\d+)/(tcp|udp)\s+(open|filtered|closed)\s+(\S+)\s*(.*)"
    )
    for match in port_pattern.finditer(raw):
        port_info = {
            "port": int(match.group(1)),
            "protocol": match.group(2),
            "state": match.group(3),
            "service": match.group(4),
            "version": match.group(5).strip() if match.group(5) else "",
        }
        if port_info["state"] == "open":
            result["ports"].append(port_info)

    # OS detection
    os_match = re.search(r"OS details:\s*(.+)", raw)
    if os_match:
        result["os_guess"] = os_match.group(1).strip()
    else:
        os_match = re.search(r"Running:\s*(.+)", raw)
        if os_match:
            result["os_guess"] = os_match.group(1).strip()

    return result


def parse_nuclei_output(raw: str) -> List[Dict[str, Any]]:
    """
    Nuclei JSONL çıxışını parse et.
    Hər sətir bir JSON tapıntısıdır.
    """
    findings = []
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            data = json.loads(line)
            findings.append({
                "template_id": data.get("template-id", "unknown"),
                "name": data.get("info", {}).get("name", "Unknown"),
                "severity": data.get("info", {}).get("severity", "info"),
                "matched_at": data.get("matched-at", ""),
                "description": data.get("info", {}).get("description", ""),
                "reference": data.get("info", {}).get("reference", []),
                "curl_command": data.get("curl-command", ""),
            })
        except json.JSONDecodeError:
            # Nuclei bəzən plain text xəbərdarlıq da çıxarır
            if "[" in line and "]" in line:
                findings.append({"raw_line": line, "severity": "info"})
    return findings


def parse_hydra_output(raw: str) -> List[Dict[str, str]]:
    """
    Hydra çıxışını parse et.
    Tapılan credential-ları çıxar.
    """
    creds = []
    # Pattern: "[22][ssh] host: 192.168.1.10   login: admin   password: admin"
    pattern = re.compile(
        r"\[(\d+)\]\[(\w+)\]\s+host:\s+(\S+)\s+login:\s+(\S+)\s+password:\s+(\S+)"
    )
    for match in pattern.finditer(raw):
        creds.append({
            "port": match.group(1),
            "service": match.group(2),
            "host": match.group(3),
            "username": match.group(4),
            "password": match.group(5),
        })
    return creds


def parse_gobuster_output(raw: str) -> List[Dict[str, Any]]:
    """Gobuster dir çıxışını parse et."""
    paths = []
    # Pattern: "/admin                (Status: 200) [Size: 1234]"
    pattern = re.compile(r"(/\S+)\s+\(Status:\s+(\d+)\)\s+\[Size:\s+(\d+)\]")
    for match in pattern.finditer(raw):
        paths.append({
            "path": match.group(1),
            "status": int(match.group(2)),
            "size": int(match.group(3)),
        })
    return paths


def parse_whatweb_output(raw: str) -> Dict[str, Any]:
    """WhatWeb çıxışını parse et — texnologiya stack-ini çıxar."""
    tech = {"technologies": [], "raw": raw.strip()}
    # WhatWeb bracket formatında çıxış verir: [Apache] [PHP/7.4] [WordPress]
    brackets = re.findall(r"\[([^\]]+)\]", raw)
    tech["technologies"] = [b.strip() for b in brackets if b.strip()]
    return tech


def parse_curl_headers(raw: str) -> Dict[str, str]:
    """curl -I çıxışını (HTTP headers) parse et."""
    headers = {}
    for line in raw.strip().splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            headers[key.strip().lower()] = value.strip()
        elif line.startswith("HTTP/"):
            headers["status_line"] = line.strip()
    return headers


def parse_generic_output(raw: str) -> str:
    """Tanınmayan alət çıxışını olduğu kimi qaytar (trunc)."""
    max_len = 4000
    if len(raw) > max_len:
        return raw[:max_len] + f"\n... [TRUNCATED — {len(raw)} total chars]"
    return raw


# Alət adına görə uyğun parser seç
PARSERS = {
    "nmap": parse_nmap_output,
    "nuclei": parse_nuclei_output,
    "hydra": parse_hydra_output,
    "gobuster": parse_gobuster_output,
    "whatweb": parse_whatweb_output,
    "curl": parse_curl_headers,
}


def auto_parse(tool_name: str, raw_output: str) -> Any:
    """Alət adına görə avtomatik uyğun parser-i seç və işlət."""
    parser = PARSERS.get(tool_name, parse_generic_output)
    try:
        return parser(raw_output)
    except Exception as e:
        logger.warning(f"Parse xətası ({tool_name}): {e}")
        return parse_generic_output(raw_output)
