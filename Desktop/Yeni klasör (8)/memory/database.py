"""
God-Mode AI Red Team Agent — SQLite Verilənlər Bazası
=====================================================
Agentin beyni — bütün tapıntılar burada saxlanılır. Tam asinxron.
"""

from __future__ import annotations
import json, logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import aiosqlite
from memory.models import (AgentStepModel, CredentialModel, ServiceModel, TargetModel, VulnerabilityModel)

logger = logging.getLogger("redteam.memory")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS targets (id INTEGER PRIMARY KEY AUTOINCREMENT, ip TEXT NOT NULL UNIQUE, hostname TEXT, os_guess TEXT, status TEXT DEFAULT 'new', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS services (id INTEGER PRIMARY KEY AUTOINCREMENT, target_id INTEGER NOT NULL REFERENCES targets(id), port INTEGER NOT NULL, protocol TEXT DEFAULT 'tcp', service_name TEXT, version TEXT, banner TEXT, scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, UNIQUE(target_id, port, protocol));
CREATE TABLE IF NOT EXISTS vulnerabilities (id INTEGER PRIMARY KEY AUTOINCREMENT, service_id INTEGER NOT NULL REFERENCES services(id), title TEXT NOT NULL, cvss_score REAL DEFAULT 0.0, severity TEXT DEFAULT 'info', cve_id TEXT, mitre_tactic TEXT, mitre_technique TEXT, proof_of_concept TEXT, false_positive INTEGER DEFAULT 0, verified INTEGER DEFAULT 0, raw_output TEXT, evidence_hash TEXT, remediation TEXT, discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS credentials (id INTEGER PRIMARY KEY AUTOINCREMENT, target_id INTEGER NOT NULL REFERENCES targets(id), service TEXT NOT NULL, username TEXT NOT NULL, password TEXT NOT NULL, source TEXT, reused_on TEXT, discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, UNIQUE(target_id, service, username));
CREATE TABLE IF NOT EXISTS agent_steps (id INTEGER PRIMARY KEY AUTOINCREMENT, step_number INTEGER NOT NULL, phase TEXT NOT NULL, thought TEXT, action_tool TEXT, action_args TEXT, observation TEXT, reflection TEXT, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS idx_services_target ON services(target_id);
CREATE INDEX IF NOT EXISTS idx_vulns_service ON vulnerabilities(service_id);
"""

class AgentDatabase:
    """Asinxron SQLite — context manager olaraq istifadə: async with AgentDatabase() as db: ..."""

    def __init__(self, db_path: str = "agent_brain.db"):
        self.db_path = Path(db_path)
        self._conn: Optional[aiosqlite.Connection] = None

    async def __aenter__(self): await self.connect(); return self
    async def __aexit__(self, *a): await self.close()

    async def connect(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(str(self.db_path))
        self._conn.row_factory = aiosqlite.Row
        await self._conn.executescript(_SCHEMA)
        await self._conn.commit()
        logger.info(f"DB hazır: {self.db_path}")

    async def close(self):
        if self._conn: await self._conn.close(); self._conn = None

    # --- TARGETS ---
    async def add_target(self, ip: str, hostname: str = None, os_guess: str = None) -> int:
        try:
            cur = await self._conn.execute("INSERT INTO targets (ip,hostname,os_guess) VALUES (?,?,?)", (ip, hostname, os_guess))
            await self._conn.commit(); return cur.lastrowid
        except aiosqlite.IntegrityError:
            cur = await self._conn.execute("SELECT id FROM targets WHERE ip=?", (ip,))
            return (await cur.fetchone())["id"]

    async def update_target_status(self, tid: int, status: str):
        await self._conn.execute("UPDATE targets SET status=? WHERE id=?", (status, tid)); await self._conn.commit()

    async def update_target_os(self, tid: int, os_guess: str):
        await self._conn.execute("UPDATE targets SET os_guess=? WHERE id=?", (os_guess, tid)); await self._conn.commit()

    async def get_all_targets(self) -> List[TargetModel]:
        cur = await self._conn.execute("SELECT * FROM targets ORDER BY id")
        return [TargetModel(**dict(r)) for r in await cur.fetchall()]

    async def get_target_by_ip(self, ip: str) -> Optional[TargetModel]:
        cur = await self._conn.execute("SELECT * FROM targets WHERE ip=?", (ip,))
        r = await cur.fetchone(); return TargetModel(**dict(r)) if r else None

    # --- SERVICES ---
    async def add_service(self, target_id: int, port: int, protocol: str = "tcp", service_name: str = None, version: str = None, banner: str = None) -> int:
        try:
            cur = await self._conn.execute("INSERT INTO services (target_id,port,protocol,service_name,version,banner) VALUES (?,?,?,?,?,?)", (target_id, port, protocol, service_name, version, banner))
            await self._conn.commit(); return cur.lastrowid
        except aiosqlite.IntegrityError:
            await self._conn.execute("UPDATE services SET service_name=COALESCE(?,service_name),version=COALESCE(?,version),banner=COALESCE(?,banner) WHERE target_id=? AND port=? AND protocol=?", (service_name, version, banner, target_id, port, protocol))
            await self._conn.commit()
            cur = await self._conn.execute("SELECT id FROM services WHERE target_id=? AND port=? AND protocol=?", (target_id, port, protocol))
            return (await cur.fetchone())["id"]

    async def get_services_for_target(self, tid: int) -> List[ServiceModel]:
        cur = await self._conn.execute("SELECT * FROM services WHERE target_id=? ORDER BY port", (tid,))
        return [ServiceModel(**dict(r)) for r in await cur.fetchall()]

    # --- VULNERABILITIES ---
    async def add_vulnerability(self, v: VulnerabilityModel) -> int:
        sev = v.severity.value if hasattr(v.severity, "value") else v.severity
        cur = await self._conn.execute("INSERT INTO vulnerabilities (service_id,title,cvss_score,severity,cve_id,mitre_tactic,mitre_technique,proof_of_concept,false_positive,verified,raw_output,evidence_hash,remediation) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (v.service_id, v.title, v.cvss_score, sev, v.cve_id, v.mitre_tactic, v.mitre_technique, v.proof_of_concept, int(v.false_positive), int(v.verified), v.raw_output, v.evidence_hash, v.remediation))
        await self._conn.commit(); return cur.lastrowid

    async def get_verified_vulnerabilities(self) -> List[VulnerabilityModel]:
        cur = await self._conn.execute("SELECT * FROM vulnerabilities WHERE verified=1 AND false_positive=0 ORDER BY cvss_score DESC")
        return [VulnerabilityModel(**dict(r)) for r in await cur.fetchall()]

    async def get_all_vulnerabilities(self) -> List[VulnerabilityModel]:
        cur = await self._conn.execute("SELECT * FROM vulnerabilities ORDER BY cvss_score DESC")
        return [VulnerabilityModel(**dict(r)) for r in await cur.fetchall()]

    async def mark_vulnerability_verified(self, vid: int, proof: str, ehash: str):
        await self._conn.execute("UPDATE vulnerabilities SET verified=1, proof_of_concept=?, evidence_hash=? WHERE id=?", (proof, ehash, vid)); await self._conn.commit()

    async def mark_false_positive(self, vid: int):
        await self._conn.execute("UPDATE vulnerabilities SET false_positive=1 WHERE id=?", (vid,)); await self._conn.commit()

    # --- CREDENTIALS ---
    async def add_credential(self, c: CredentialModel) -> int:
        try:
            cur = await self._conn.execute("INSERT INTO credentials (target_id,service,username,password,source) VALUES (?,?,?,?,?)", (c.target_id, c.service, c.username, c.password, c.source))
            await self._conn.commit(); return cur.lastrowid
        except aiosqlite.IntegrityError: return -1

    async def get_credentials_for_target(self, tid: int) -> List[CredentialModel]:
        cur = await self._conn.execute("SELECT * FROM credentials WHERE target_id=?", (tid,))
        return [CredentialModel(**dict(r)) for r in await cur.fetchall()]

    async def get_all_credentials(self) -> List[CredentialModel]:
        cur = await self._conn.execute("SELECT * FROM credentials")
        return [CredentialModel(**dict(r)) for r in await cur.fetchall()]

    # --- AGENT STEPS ---
    async def log_step(self, step_number: int, phase: str, thought: str, action_tool: str, action_args: Dict[str, Any], observation: str = None, reflection: str = None) -> int:
        cur = await self._conn.execute("INSERT INTO agent_steps (step_number,phase,thought,action_tool,action_args,observation,reflection) VALUES (?,?,?,?,?,?,?)",
            (step_number, phase, thought, action_tool, json.dumps(action_args, ensure_ascii=False), observation, reflection))
        await self._conn.commit(); return cur.lastrowid

    async def update_step_observation(self, sid: int, observation: str, reflection: str = None):
        await self._conn.execute("UPDATE agent_steps SET observation=?, reflection=? WHERE id=?", (observation, reflection, sid)); await self._conn.commit()

    async def get_last_n_steps(self, n: int = 10) -> List[AgentStepModel]:
        cur = await self._conn.execute("SELECT * FROM agent_steps ORDER BY step_number DESC LIMIT ?", (n,))
        return [AgentStepModel(**dict(r)) for r in reversed(await cur.fetchall())]

    async def get_total_steps(self) -> int:
        cur = await self._conn.execute("SELECT COUNT(*) as cnt FROM agent_steps")
        return (await cur.fetchone())["cnt"]

    async def get_target_by_ip_or_id(self, target_id_or_ip) -> Optional[TargetModel]:
        """Target-i ID və ya IP ilə tap."""
        if isinstance(target_id_or_ip, int):
            cur = await self._conn.execute("SELECT * FROM targets WHERE id=?", (target_id_or_ip,))
        else:
            cur = await self._conn.execute("SELECT * FROM targets WHERE ip=?", (str(target_id_or_ip),))
        r = await cur.fetchone(); return TargetModel(**dict(r)) if r else None

    # --- SUMMARY ---
    async def get_scan_summary(self) -> Dict[str, Any]:
        t = await (await self._conn.execute("SELECT COUNT(*) as c FROM targets")).fetchone()
        s = await (await self._conn.execute("SELECT COUNT(*) as c FROM services")).fetchone()
        v = await (await self._conn.execute("SELECT COUNT(*) as c FROM vulnerabilities WHERE false_positive=0")).fetchone()
        vr = await (await self._conn.execute("SELECT COUNT(*) as c FROM vulnerabilities WHERE verified=1")).fetchone()
        cr = await (await self._conn.execute("SELECT COUNT(*) as c FROM credentials")).fetchone()
        st = await (await self._conn.execute("SELECT COUNT(*) as c FROM agent_steps")).fetchone()
        return {"total_targets": t["c"], "total_services": s["c"], "total_vulnerabilities": v["c"], "verified_vulnerabilities": vr["c"], "credentials_found": cr["c"], "total_steps": st["c"]}
