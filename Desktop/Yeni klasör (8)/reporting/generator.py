"""
God-Mode AI Red Team Agent — Report Generator
==============================================
Tapıntıları Markdown və HTML formatında hesabat kimi çıxarır.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from jinja2 import Template

from memory.database import AgentDatabase
from memory.models import VulnerabilityModel, Severity
from reporting.mitre_mapper import get_technique_info, generate_attack_heatmap

logger = logging.getLogger("redteam.reporting")


class ReportGenerator:
    """Hesabat yaradıcı — Markdown, HTML, JSON formatında."""

    def __init__(self, db: AgentDatabase, output_dir: str = "./reports"):
        self.db = db
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    async def generate_all(self, target: str, scan_start: datetime, scan_end: datetime,
                           executive_summary: str = "", attack_narrative: str = "") -> dict:
        """Bütün formatlarda hesabat yarat."""
        vulns = await self.db.get_all_vulnerabilities()
        creds = await self.db.get_all_credentials()
        summary = await self.db.get_scan_summary()
        steps = await self.db.get_last_n_steps(100)

        # MITRE mapping
        mitre_techs = [v.mitre_technique for v in vulns if v.mitre_technique]
        heatmap = generate_attack_heatmap(mitre_techs)

        report_data = {
            "target": target,
            "scan_start": scan_start.isoformat(),
            "scan_end": scan_end.isoformat(),
            "duration": str(scan_end - scan_start),
            "summary": summary,
            "executive_summary": executive_summary,
            "attack_narrative": attack_narrative,
            "vulnerabilities": [self._vuln_to_dict(v) for v in vulns if not v.false_positive],
            "credentials": [{"service": c.service, "username": c.username, "source": c.source} for c in creds],
            "mitre_heatmap": heatmap,
            "total_steps": len(steps),
        }

        paths = {}
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Markdown
        md_path = self.output_dir / f"report_{ts}.md"
        md_path.write_text(self._render_markdown(report_data), encoding="utf-8")
        paths["markdown"] = str(md_path)
        logger.info(f"Markdown hesabat: {md_path}")

        # JSON
        json_path = self.output_dir / f"report_{ts}.json"
        json_path.write_text(json.dumps(report_data, indent=2, ensure_ascii=False), encoding="utf-8")
        paths["json"] = str(json_path)

        # HTML
        html_path = self.output_dir / f"report_{ts}.html"
        html_path.write_text(self._render_html(report_data), encoding="utf-8")
        paths["html"] = str(html_path)

        return paths

    def _vuln_to_dict(self, v: VulnerabilityModel) -> dict:
        mitre = get_technique_info(v.mitre_technique) if v.mitre_technique else {}
        return {
            "title": v.title,
            "severity": v.severity.value if hasattr(v.severity, "value") else v.severity,
            "cvss_score": v.cvss_score,
            "cve_id": v.cve_id,
            "mitre_tactic": mitre.get("tactic_name", v.mitre_tactic),
            "mitre_technique": f"{v.mitre_technique} - {mitre.get('technique_name', '')}" if v.mitre_technique else "N/A",
            "proof_of_concept": v.proof_of_concept or "N/A",
            "evidence_hash": v.evidence_hash,
            "verified": v.verified,
            "remediation": v.remediation or "N/A",
        }

    def _render_markdown(self, data: dict) -> str:
        """Markdown hesabat şablonu."""
        lines = [
            f"# 🔴 Red Team Hesabatı — {data['target']}",
            f"",
            f"**Tarix:** {data['scan_start']} — {data['scan_end']}",
            f"**Müddət:** {data['duration']}",
            f"**Ümumi Addım:** {data['total_steps']}",
            f"",
            f"---",
            f"## Executive Summary",
            f"{data.get('executive_summary', 'N/A')}",
            f"",
            f"## Statistika",
            f"| Metrik | Dəyər |",
            f"|--------|-------|",
            f"| Tapılan Xidmətlər | {data['summary']['total_services']} |",
            f"| Zəifliklər | {data['summary']['total_vulnerabilities']} |",
            f"| Təsdiqlənmiş | {data['summary']['verified_vulnerabilities']} |",
            f"| Credential-lar | {data['summary']['credentials_found']} |",
            f"",
        ]

        if data["vulnerabilities"]:
            lines.append("---")
            lines.append("## Tapılan Zəifliklər")
            lines.append("")
            for i, v in enumerate(data["vulnerabilities"], 1):
                sev = v["severity"].upper()
                lines.extend([
                    f"### {i}. [{sev}] {v['title']}",
                    f"",
                    f"| Sahə | Dəyər |",
                    f"|------|-------|",
                    f"| CVSS | **{v['cvss_score']}** |",
                    f"| CVE | {v['cve_id'] or 'N/A'} |",
                    f"| MITRE Tactic | {v['mitre_tactic'] or 'N/A'} |",
                    f"| MITRE Technique | {v['mitre_technique']} |",
                    f"| Təsdiqlənmiş | {'✅ Bəli' if v['verified'] else '❌ Xeyr'} |",
                    f"| Evidence Hash | `{v['evidence_hash'][:16]}...` |" if v.get("evidence_hash") else "",
                    f"",
                    f"**Proof of Concept:**",
                    f"```",
                    f"{v['proof_of_concept']}",
                    f"```",
                    f"",
                    f"**Remediation:**",
                    f"{v['remediation']}",
                    f"",
                ])

        if data.get("mitre_heatmap"):
            lines.extend(["---", data["mitre_heatmap"], ""])

        if data.get("attack_narrative"):
            lines.extend(["---", "## Attack Narrative", data["attack_narrative"], ""])

        return "\n".join(lines)

    def _render_html(self, data: dict) -> str:
        """Sadə HTML hesabat."""
        md_content = self._render_markdown(data)
        return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Red Team Report — {data['target']}</title>
<style>body{{font-family:Inter,sans-serif;max-width:900px;margin:2rem auto;padding:1rem;background:#0a0e17;color:#e2e8f0;}}
h1,h2,h3{{color:#ef4444;}}table{{border-collapse:collapse;width:100%;margin:1rem 0;}}
td,th{{border:1px solid #1e293b;padding:0.5rem;text-align:left;}}
pre{{background:#111827;padding:1rem;border-radius:8px;overflow-x:auto;}}
code{{color:#06b6d4;}}</style></head>
<body><pre>{md_content}</pre></body></html>"""
