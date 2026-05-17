"""
God-Mode AI Red Team Agent — Docker Sandbox Manager
====================================================
Kali Linux Docker konteynerinin lifecycle-ını idarə edir:
- Konteyner yarat / yoxla / sil
- Konteyner içində komanda icra et
- Alət quraşdırması (auto-provisioning)
Həm Windows (Docker Desktop), həm Ubuntu (Docker Engine) ilə işləyir.
"""

import asyncio
import logging
import platform
from pathlib import Path
from typing import Optional, Tuple

from sandbox.sanitizer import build_safe_docker_exec, sanitize_command

logger = logging.getLogger("redteam.docker")

# Defolt konfiqurasiya
DEFAULT_IMAGE = "kalilinux/kali-rolling"
DEFAULT_CONTAINER = "redteam_sandbox"
DEFAULT_TOOLS = [
    "nmap", "nuclei", "sqlmap", "hydra", "whatweb", "nikto",
    "gobuster", "dirb", "seclists", "curl", "netcat-openbsd", "jq",
]
COMMAND_TIMEOUT = 300  # 5 dəqiqə


class DockerManager:
    """
    Kali Linux Docker sandbox-unu idarə edir.
    Agent bütün təhlükəsizlik alətlərini bu konteynerdə icra edir.
    """

    def __init__(
        self,
        image: str = DEFAULT_IMAGE,
        container_name: str = DEFAULT_CONTAINER,
        results_dir: str = "./results",
        tools: list = None,
    ):
        self.image = image
        self.container_name = container_name
        self.results_dir = Path(results_dir).resolve()
        self.tools = tools or DEFAULT_TOOLS
        self._is_running = False

    # ------------------------------------------
    # LIFECYCLE
    # ------------------------------------------

    async def ensure_ready(self) -> bool:
        """Konteynerin hazır olduğuna əmin ol. Yoxdursa yarat."""
        if await self._is_container_running():
            logger.info(f"Sandbox artıq işləyir: {self.container_name}")
            self._is_running = True
            return True

        # Konteyner mövcuddur amma dayanıb?
        if await self._container_exists():
            logger.info("Sandbox mövcuddur, yenidən başladılır...")
            await self._run_cmd(["docker", "start", self.container_name])
            self._is_running = True
            return True

        # Yeni konteyner yarat
        logger.info(f"Yeni sandbox yaradılır: {self.image}...")
        return await self._create_container()

    async def _create_container(self) -> bool:
        """Yeni Kali konteyner yarat."""
        self.results_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            "docker", "run", "-d",
            "--name", self.container_name,
            "--network", "host",
            "--cap-add", "NET_RAW",
            "--cap-add", "NET_ADMIN",
            "-v", f"{self.results_dir}:/results",
            self.image,
            "tail", "-f", "/dev/null",  # Konteyneri diri saxla
        ]

        code, out, err = await self._run_cmd(cmd)
        if code != 0:
            # Image yoxdursa, əvvəlcə endir
            if "Unable to find image" in err or "No such image" in err:
                logger.info(f"Docker image endirilir: {self.image} (bu bir müddət çəkə bilər)...")
                await self._run_cmd(["docker", "pull", self.image], timeout=600)
                code, out, err = await self._run_cmd(cmd)

            if code != 0:
                logger.error(f"Konteyner yaradıla bilmədi: {err}")
                return False

        self._is_running = True
        logger.info("Sandbox yaradıldı. Alətlər quraşdırılır...")
        await self._install_tools()
        return True

    async def _install_tools(self) -> None:
        """Lazımi alətləri konteyner içinə quraşdır."""
        logger.info("apt-get update icra edilir...")
        await self.exec_raw("apt-get update -qq")

        # Bir əmrdə bütün alətləri quraşdır
        tools_str = " ".join(self.tools)
        logger.info(f"Alətlər quraşdırılır: {tools_str}")
        await self.exec_raw(
            f"apt-get install -y -qq --no-install-recommends {tools_str}",
            timeout=600,
        )
        logger.info("Bütün alətlər quraşdırıldı ✓")

    async def destroy(self) -> None:
        """Konteyneri dayandır və sil."""
        logger.info(f"Sandbox silinir: {self.container_name}")
        await self._run_cmd(["docker", "stop", self.container_name])
        await self._run_cmd(["docker", "rm", "-f", self.container_name])
        self._is_running = False

    # ------------------------------------------
    # COMMAND EXECUTION
    # ------------------------------------------

    async def exec_tool(self, tool_name: str, args: list, timeout: int = COMMAND_TIMEOUT) -> Tuple[int, str]:
        """
        Sanitarizasiya edilmiş aləti konteyner içində icra et.
        Returns: (return_code, output)
        """
        # Sanitize
        safe_args = sanitize_command(tool_name, args)

        # Docker exec əmrini qur
        docker_cmd = build_safe_docker_exec(self.container_name, safe_args)

        code, stdout, stderr = await self._run_cmd(docker_cmd, timeout=timeout)
        output = stdout if stdout else stderr
        return code, output

    async def exec_raw(self, command: str, timeout: int = COMMAND_TIMEOUT) -> Tuple[int, str]:
        """
        Xam komandanı (sanitize edilmədən) konteyner içində icra et.
        DİQQƏT: Yalnız daxili istifadə üçün (alət quraşdırması və s.)
        AI-nin göndərdiyi komandalar HEÇVAXT bu metoddan keçməməlidir.
        """
        docker_cmd = ["docker", "exec", self.container_name, "bash", "-c", command]
        code, stdout, stderr = await self._run_cmd(docker_cmd, timeout=timeout)
        return code, stdout if stdout else stderr

    # ------------------------------------------
    # STATUS CHECKS
    # ------------------------------------------

    async def _is_container_running(self) -> bool:
        """Konteynerin işlədiyini yoxla."""
        code, out, _ = await self._run_cmd(
            ["docker", "inspect", "-f", "{{.State.Running}}", self.container_name]
        )
        return code == 0 and "true" in out.lower()

    async def _container_exists(self) -> bool:
        """Konteynerin mövcud olub-olmadığını yoxla."""
        code, _, _ = await self._run_cmd(
            ["docker", "inspect", self.container_name]
        )
        return code == 0

    async def is_docker_available(self) -> bool:
        """Docker daemon-un işlədiyini yoxla."""
        code, _, _ = await self._run_cmd(["docker", "info"])
        if code != 0:
            logger.error("Docker daemon işləmir! Docker Desktop/Engine-i başladın.")
            return False
        return True

    async def get_container_info(self) -> dict:
        """Konteyner haqqında məlumat."""
        return {
            "name": self.container_name,
            "image": self.image,
            "running": self._is_running,
            "results_dir": str(self.results_dir),
        }

    # ------------------------------------------
    # SUBPROCESS HELPER
    # ------------------------------------------

    @staticmethod
    async def _run_cmd(
        cmd: list, timeout: int = COMMAND_TIMEOUT
    ) -> Tuple[int, str, str]:
        """Asinxron subprocess icra et."""
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )
            return (
                proc.returncode,
                stdout.decode("utf-8", errors="replace"),
                stderr.decode("utf-8", errors="replace"),
            )
        except asyncio.TimeoutError:
            proc.kill()
            return -1, "", f"Komanda {timeout}s timeout-a düşdü"
        except FileNotFoundError:
            return -1, "", "Docker tapılmadı. PATH-ə əlavə edin."
        except Exception as e:
            return -1, "", str(e)
