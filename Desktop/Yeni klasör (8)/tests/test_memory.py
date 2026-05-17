"""Tests — Memory (SQLite Database)"""
import asyncio
import pytest
from pathlib import Path
from memory.database import AgentDatabase
from memory.models import VulnerabilityModel, CredentialModel, Severity

TEST_DB = "test_agent_brain.db"


@pytest.fixture
def db():
    """Test verilənlər bazası fixture."""
    async def _setup():
        d = AgentDatabase(TEST_DB)
        await d.connect()
        return d
    _db = asyncio.get_event_loop().run_until_complete(_setup())
    yield _db
    asyncio.get_event_loop().run_until_complete(_db.close())
    Path(TEST_DB).unlink(missing_ok=True)


class TestTargets:
    def test_add_target(self, db):
        async def _test():
            tid = await db.add_target("192.168.1.10")
            assert tid > 0
        asyncio.get_event_loop().run_until_complete(_test())

    def test_duplicate_target(self, db):
        async def _test():
            id1 = await db.add_target("10.0.0.1")
            id2 = await db.add_target("10.0.0.1")
            assert id1 == id2
        asyncio.get_event_loop().run_until_complete(_test())


class TestServices:
    def test_add_service(self, db):
        async def _test():
            tid = await db.add_target("192.168.1.20")
            sid = await db.add_service(tid, 80, "tcp", "http", "Apache 2.4.49")
            assert sid > 0
            services = await db.get_services_for_target(tid)
            assert len(services) == 1
            assert services[0].port == 80
        asyncio.get_event_loop().run_until_complete(_test())


class TestVulnerabilities:
    def test_add_vulnerability(self, db):
        async def _test():
            tid = await db.add_target("192.168.1.30")
            sid = await db.add_service(tid, 443, "tcp", "https")
            vuln = VulnerabilityModel(
                service_id=sid, title="Test CVE", cvss_score=9.8,
                severity=Severity.CRITICAL, cve_id="CVE-2021-44228",
            )
            vid = await db.add_vulnerability(vuln)
            assert vid > 0
        asyncio.get_event_loop().run_until_complete(_test())


class TestAgentSteps:
    def test_log_step(self, db):
        async def _test():
            sid = await db.log_step(1, "recon", "Port skanı lazımdır", "nmap", {"target": "192.168.1.1"})
            assert sid > 0
            steps = await db.get_last_n_steps(5)
            assert len(steps) == 1
        asyncio.get_event_loop().run_until_complete(_test())
