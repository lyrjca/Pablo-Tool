"""
God-Mode AI Red Team Agent — CLI Entry Point
=============================================
İstifadə:
    python main.py scan --target 192.168.1.10
    python main.py scan --target 192.168.1.10 --profile stealth
    python main.py scan --target 192.168.1.10 --profile aggressive --max-steps 50
    python main.py dashboard
"""

import asyncio
import logging
import os
import sys
from pathlib import Path

import click
import yaml
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

# .env faylını yüklə
load_dotenv()

console = Console()

# Logging qurulumu
def setup_logging(level: str = "INFO", log_file: str = None):
    """Logging-i qur — həm konsol, həm fayl."""
    fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    handlers = [logging.StreamHandler(sys.stdout)]
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
    logging.basicConfig(level=getattr(logging, level.upper()), format=fmt, handlers=handlers)


def _resolve_env_vars(d: dict) -> dict:
    """Dict içindəki bütün ${ENV_VAR} dəyərlərini rekursiv həll et."""
    for key, value in d.items():
        if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
            d[key] = os.getenv(value[2:-1], "")
        elif isinstance(value, dict):
            _resolve_env_vars(value)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                if isinstance(item, dict):
                    _resolve_env_vars(item)
                elif isinstance(item, str) and item.startswith("${") and item.endswith("}"):
                    value[i] = os.getenv(item[2:-1], "")
    return d


def load_config(config_path: str = "config.yaml") -> dict:
    """YAML konfiqurasiya faylını yüklə və bütün env dəyişənlərini yerləşdir."""
    path = Path(config_path)
    if not path.exists():
        console.print(f"[red]Konfiqurasiya faylı tapılmadı: {config_path}[/red]")
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # Bütün ${ENV_VAR} formatlarını rekursiv həll et
    _resolve_env_vars(config)
    return config


BANNER = """
 ██████╗ ██╗  ██╗ ██████╗ ███████╗████████╗
██╔════╝ ██║  ██║██╔═══██╗██╔════╝╚══██╔══╝
██║  ███╗███████║██║   ██║███████╗   ██║   
██║   ██║██╔══██║██║   ██║╚════██║   ██║   
╚██████╔╝██║  ██║╚██████╔╝███████║   ██║   
 ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝   
    ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗
    ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║
    ██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║
    ██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║
    ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║
    ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝
     God-Mode AI Red Team Agent v2.0
     Multi-LLM: Groq | OpenRouter | Gemini | Cerebras
"""


@click.group()
def cli():
    """God-Mode AI Red Team Agent — Tam Avtonom Kibertəhlükəsizlik Agenti"""
    pass


@cli.command()
@click.option("--target", "-t", required=True, help="Hədəf IP və ya domain (məs: 192.168.1.10)")
@click.option("--profile", "-p", default="normal", type=click.Choice(["stealth", "normal", "aggressive"]))
@click.option("--max-steps", "-s", default=None, type=int, help="Maksimum addım sayı")
@click.option("--provider", default=None, type=click.Choice(["groq", "openrouter", "gemini", "cerebras", "fallback"]), help="LLM provider")
@click.option("--config", "-c", default="config.yaml", help="Konfiqurasiya faylı")
def scan(target: str, profile: str, max_steps: int, provider: str, config: str):
    """Tam avtonom Red Team skanını başlat."""
    console.print(Panel(Text(BANNER, style="bold red"), border_style="red"))

    cfg = load_config(config)
    cfg["agent"]["aggression_profile"] = profile
    if max_steps:
        cfg["agent"]["max_steps"] = max_steps
    if provider:
        cfg.setdefault("llm", {})["provider"] = provider

    log_cfg = cfg.get("logging", {})
    setup_logging(log_cfg.get("level", "INFO"), log_cfg.get("file"))

    # API key yoxlaması — aktiv provider üçün
    llm_cfg = cfg.get("llm", {})
    active_provider = llm_cfg.get("provider", "groq")
    if active_provider != "fallback":
        p_cfg = llm_cfg.get(active_provider, {})
        if not p_cfg.get("api_key"):
            env_var = {"groq": "GROQ_API_KEY", "openrouter": "OPENROUTER_API_KEY",
                       "gemini": "GOOGLE_API_KEY", "cerebras": "CEREBRAS_API_KEY"}.get(active_provider, "API_KEY")
            console.print(f"[red]XƏTA: {env_var} təyin edilməyib![/red]")
            console.print("  1. .env.example faylını .env olaraq kopyalayın")
            console.print(f"  2. {env_var} dəyərini yazın")
            sys.exit(1)

    console.print(f"[green]🎯 Hədəf:[/green] {target}")
    console.print(f"[green]⚡ Profil:[/green] {profile}")
    console.print(f"[green]🤖 Provider:[/green] {active_provider}")
    console.print(f"[green]🔄 Max Addım:[/green] {cfg['agent']['max_steps']}")
    console.print()

    # Orchestrator-u işə sal
    from core.orchestrator import Orchestrator
    agent = Orchestrator(cfg)
    result = asyncio.run(agent.run(target))

    # Nəticəni göstər
    if "error" in result:
        console.print(f"[red]XƏTA: {result['error']}[/red]")
    else:
        console.print(Panel(
            f"[green]✅ Skan tamamlandı![/green]\n"
            f"Müddət: {result.get('scan_duration', '?')}\n"
            f"Xidmətlər: {result.get('total_services', 0)}\n"
            f"Zəifliklər: {result.get('total_vulnerabilities', 0)}\n"
            f"Təsdiqlənmiş: {result.get('verified_vulnerabilities', 0)}\n"
            f"Credential-lar: {result.get('credentials_found', 0)}",
            title="Nəticə", border_style="green"
        ))


@cli.command()
@click.option("--host", default="127.0.0.1", help="Dashboard host")
@click.option("--port", default=8443, type=int, help="Dashboard port")
def dashboard(host: str, port: int):
    """Real-time Web Dashboard-ı başlat."""
    console.print(f"[blue]🌐 Dashboard başladılır: http://{host}:{port}[/blue]")
    import uvicorn
    from dashboard.server import app
    uvicorn.run(app, host=host, port=port)


@cli.command()
def status():
    """Son skanın statusunu göstər."""
    async def _status():
        from memory.database import AgentDatabase
        db = AgentDatabase("agent_brain.db")
        await db.connect()
        summary = await db.get_scan_summary()
        await db.close()
        return summary

    result = asyncio.run(_status())
    console.print(Panel(str(result), title="Son Skan Statusu", border_style="cyan"))


if __name__ == "__main__":
    cli()
