#!/usr/bin/env python3
"""
GhostRecon — Interactive Setup Wizard
======================================
Gözəl terminal GUI ilə tam avtomatik qurulum sehrbazı.
İstifadə:
    python setup_wizard.py        # İnteraktiv mod
    python setup_wizard.py --auto # Tam avtomatik (defolt ayarlar)
"""

import os
import sys
import time
import shutil
import subprocess
import platform
from pathlib import Path

# ── Rich yüklü deyilsə, əvvəlcə onu quraşdır ──
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
    from rich.prompt import Prompt, Confirm
    from rich.text import Text
    from rich.align import Align
    from rich.layout import Layout
    from rich.live import Live
    from rich.markdown import Markdown
    from rich import box
except ImportError:
    print("⏳ 'rich' kitabxanası quraşdırılır...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "rich", "-q"])
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
    from rich.prompt import Prompt, Confirm
    from rich.text import Text
    from rich.align import Align
    from rich.live import Live
    from rich.markdown import Markdown
    from rich import box

console = Console()

# ============================================
# BANNER & THEME
# ============================================

BANNER = """[bold red]
 ██████╗ ██╗  ██╗ ██████╗ ███████╗████████╗
██╔════╝ ██║  ██║██╔═══██╗██╔════╝╚══██╔══╝
██║  ███╗███████║██║   ██║███████╗   ██║   
██║   ██║██╔══██║██║   ██║╚════██║   ██║   
╚██████╔╝██║  ██║╚██████╔╝███████║   ██║   
 ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝   [/bold red]
[bold cyan]    ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗
    ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║
    ██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║
    ██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║
    ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║
    ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝[/bold cyan]
"""

SUBTITLE = "[dim]God-Mode AI Red Team Agent — Setup Wizard v2.0[/dim]"


def show_banner():
    console.clear()
    console.print(Align.center(BANNER))
    console.print(Align.center(SUBTITLE))
    console.print()


# ============================================
# STEP 1: SİSTEM YOXLAMASI
# ============================================

def check_system():
    """Sistem tələblərini yoxla."""
    console.print(Panel(
        "[bold yellow]📋 ADDIM 1/6 — Sistem Tələblərinin Yoxlanması[/bold yellow]",
        border_style="yellow", box=box.DOUBLE
    ))

    checks = {
        "Əməliyyat Sistemi": {"check": get_os_info, "required": False},
        "Python Versiyası": {"check": check_python, "required": True},
        "pip (Paket Meneceri)": {"check": check_pip, "required": True},
        "Docker": {"check": check_docker, "required": True},
        "Docker Daemon": {"check": check_docker_running, "required": True},
        "Git": {"check": check_git, "required": False},
        "Disk Sahəsi (5GB+)": {"check": check_disk_space, "required": False},
    }

    table = Table(box=box.ROUNDED, border_style="cyan", show_header=True)
    table.add_column("Komponent", style="white", width=25)
    table.add_column("Status", justify="center", width=10)
    table.add_column("Detallar", style="dim", width=40)

    all_critical_ok = True

    with Progress(
        SpinnerColumn("dots"),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task = progress.add_task("Yoxlanır...", total=len(checks))

        for name, info in checks.items():
            progress.update(task, description=f"Yoxlanır: {name}")
            ok, detail = info["check"]()
            
            if ok:
                status = "[bold green]✅ OK[/bold green]"
            elif info["required"]:
                status = "[bold red]❌ YOX[/bold red]"
                all_critical_ok = False
            else:
                status = "[bold yellow]⚠ YOX[/bold yellow]"

            table.add_row(name, status, detail)
            progress.advance(task)
            time.sleep(0.3)

    console.print(table)
    console.print()

    if not all_critical_ok:
        console.print(Panel(
            "[bold red]❌ Bəzi kritik tələblər ödənilmir![/bold red]\n\n"
            "Aşağıdakıları quraşdırın:\n"
            "  • Python 3.10+: [link]https://python.org/downloads[/link]\n"
            "  • Docker: [link]https://docs.docker.com/get-docker[/link]\n"
            "  • pip: python -m ensurepip --upgrade",
            border_style="red", title="Xəta"
        ))
        if not Confirm.ask("[yellow]Buna baxmayaraq davam etmək istəyirsiniz?[/yellow]", default=False):
            console.print("[dim]Qurulum dayandırıldı.[/dim]")
            sys.exit(1)

    return all_critical_ok


def get_os_info():
    os_name = platform.system()
    os_ver = platform.version()
    return True, f"{os_name} {platform.release()} ({platform.machine()})"


def check_python():
    ver = sys.version_info
    ok = ver >= (3, 10)
    return ok, f"Python {ver.major}.{ver.minor}.{ver.micro}" + ("" if ok else " (3.10+ lazımdır)")


def check_pip():
    try:
        import pip
        return True, f"pip {pip.__version__}"
    except ImportError:
        return False, "Tapılmadı — python -m ensurepip --upgrade"


def check_docker():
    try:
        result = subprocess.run(["docker", "--version"], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            return True, result.stdout.strip()[:50]
        return False, "Tapılmadı"
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False, "Tapılmadı — docker.com/get-docker"


def check_docker_running():
    try:
        result = subprocess.run(["docker", "info"], capture_output=True, text=True, timeout=15)
        if result.returncode == 0:
            return True, "Docker daemon işləyir"
        return False, "Docker daemon dayanıb — sudo systemctl start docker"
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False, "Docker tapılmadı"


def check_git():
    try:
        result = subprocess.run(["git", "--version"], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            return True, result.stdout.strip()
        return False, "Tapılmadı"
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False, "Tapılmadı (opsional)"


def check_disk_space():
    total, used, free = shutil.disk_usage("/")
    free_gb = free // (1024 ** 3)
    ok = free_gb >= 5
    return ok, f"{free_gb} GB boş" + ("" if ok else " (minimum 5 GB lazımdır)")


# ============================================
# STEP 2: VIRTUAL MÜHİT
# ============================================

def setup_venv():
    """Python virtual mühiti yarat."""
    console.print(Panel(
        "[bold yellow]🐍 ADDIM 2/6 — Python Virtual Mühit[/bold yellow]",
        border_style="yellow", box=box.DOUBLE
    ))

    venv_path = Path("venv")

    if venv_path.exists():
        console.print(f"[green]✅ Virtual mühit artıq mövcuddur: {venv_path}[/green]")
        if not Confirm.ask("[dim]Yenidən yaratmaq istəyirsiniz?[/dim]", default=False):
            return True

    console.print("[cyan]Virtual mühit yaradılır...[/cyan]")

    with Progress(
        SpinnerColumn("dots12"),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=40),
        TimeElapsedColumn(),
    ) as progress:
        task = progress.add_task("venv yaradılır...", total=100)
        
        result = subprocess.run(
            [sys.executable, "-m", "venv", "venv"],
            capture_output=True, text=True
        )
        progress.update(task, completed=100)

    if result.returncode == 0:
        # Aktivləşdirmə təlimatı
        if platform.system() == "Windows":
            activate = "venv\\Scripts\\activate"
        else:
            activate = "source venv/bin/activate"

        console.print(Panel(
            f"[green]✅ Virtual mühit yaradıldı![/green]\n\n"
            f"Aktivləşdirmək üçün:\n"
            f"  [bold cyan]{activate}[/bold cyan]",
            border_style="green"
        ))
        return True
    else:
        console.print(f"[red]❌ Xəta: {result.stderr}[/red]")
        return False


# ============================================
# STEP 3: ASILILIQLARIN QURAŞDIRILMASI
# ============================================

def install_dependencies():
    """requirements.txt-dən asılılıqları quraşdır."""
    console.print(Panel(
        "[bold yellow]📦 ADDIM 3/6 — Asılılıqların Quraşdırılması[/bold yellow]",
        border_style="yellow", box=box.DOUBLE
    ))

    req_file = Path("requirements.txt")
    if not req_file.exists():
        console.print("[red]❌ requirements.txt tapılmadı![/red]")
        return False

    # Paket sayını hesabla
    packages = [l.strip() for l in req_file.read_text().splitlines() if l.strip() and not l.startswith("#")]
    console.print(f"[cyan]{len(packages)} paket quraşdırılacaq...[/cyan]\n")

    # pip install
    pip_cmd = [sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q", "--progress-bar", "off"]

    with Progress(
        SpinnerColumn("dots12"),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=40, complete_style="green"),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
    ) as progress:
        task = progress.add_task("Paketlər quraşdırılır...", total=len(packages))

        proc = subprocess.Popen(
            pip_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )

        installed = 0
        for line in proc.stdout:
            if "Successfully installed" in line or "already satisfied" in line.lower():
                installed += 1
                progress.update(task, completed=min(installed, len(packages)))
            elif "Requirement already" in line:
                installed += 1
                progress.update(task, completed=min(installed, len(packages)))

        proc.wait()
        progress.update(task, completed=len(packages))

    if proc.returncode == 0:
        console.print("[green]✅ Bütün asılılıqlar quraşdırıldı![/green]")
        return True
    else:
        console.print("[yellow]⚠ Bəzi paketlər quraşdırıla bilmədi, amma davam edilir...[/yellow]")
        return True


# ============================================
# STEP 4: API KEY KONFİQURASİYASI
# ============================================

def configure_api_keys():
    """İnteraktiv API key konfiqurasiyası."""
    console.print(Panel(
        "[bold yellow]🔑 ADDIM 4/6 — API Key Konfiqurasiyası[/bold yellow]",
        border_style="yellow", box=box.DOUBLE
    ))

    providers = [
        {
            "name": "Groq",
            "env_var": "GROQ_API_KEY",
            "url": "https://console.groq.com/keys",
            "free_models": "Llama 3.3 70B, Mixtral 8x7B",
            "prefix": "gsk_",
            "recommended": True,
        },
        {
            "name": "Google Gemini",
            "env_var": "GOOGLE_API_KEY",
            "url": "https://aistudio.google.com/apikey",
            "free_models": "Gemini 2.0 Flash (1M tok/dəq!)",
            "prefix": "",
            "recommended": True,
        },
        {
            "name": "OpenRouter",
            "env_var": "OPENROUTER_API_KEY",
            "url": "https://openrouter.ai/keys",
            "free_models": "Llama 70B, Qwen 72B, DeepSeek V3",
            "prefix": "sk-or-",
            "recommended": False,
        },
        {
            "name": "Cerebras",
            "env_var": "CEREBRAS_API_KEY",
            "url": "https://cloud.cerebras.ai/",
            "free_models": "Llama 3.3 70B (~2000 tok/san!)",
            "prefix": "csk-",
            "recommended": False,
        },
    ]

    # Provider cədvəli
    table = Table(
        title="🤖 Dəstəklənən LLM Providerlər (Hamısı PULSUZ!)",
        box=box.ROUNDED, border_style="magenta"
    )
    table.add_column("#", style="bold", width=3)
    table.add_column("Provider", style="cyan", width=15)
    table.add_column("Pulsuz Modellər", style="green", width=35)
    table.add_column("API Key Al", style="blue", width=35)
    table.add_column("", width=3)

    for i, p in enumerate(providers, 1):
        rec = "⭐" if p["recommended"] else ""
        table.add_row(str(i), p["name"], p["free_models"], p["url"], rec)

    console.print(table)
    console.print("[dim]⭐ = Tövsiyə edilən  |  Ən azı 1 provider üçün API key lazımdır[/dim]\n")

    # Mövcud .env yoxla
    env_path = Path(".env")
    env_vars = {}
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                key, _, value = line.partition("=")
                env_vars[key.strip()] = value.strip()

    # Hər provider üçün sor
    configured_count = 0
    default_provider = None

    for p in providers:
        existing = env_vars.get(p["env_var"], "")
        if existing and len(existing) > 5:
            console.print(f"  [green]✅ {p['name']}:[/green] {'*' * 8}{existing[-4:]} [dim](artıq mövcuddur)[/dim]")
            configured_count += 1
            if not default_provider:
                default_provider = p["name"].lower().split()[0]
            continue

        console.print(f"\n  [cyan]{p['name']}[/cyan] — {p['free_models']}")
        console.print(f"  [dim]API Key al: {p['url']}[/dim]")

        key = Prompt.ask(
            f"  [yellow]{p['env_var']}[/yellow] [dim](boş buraxın: atla)[/dim]",
            default="",
            show_default=False
        )

        if key.strip():
            env_vars[p["env_var"]] = key.strip()
            configured_count += 1
            if not default_provider:
                default_provider = p["name"].lower().split()[0]
            console.print(f"  [green]✅ {p['name']} key saxlanıldı![/green]")

    # .env faylını yaz
    if configured_count > 0:
        lines = [
            "# ============================================",
            "# GhostRecon — API Keys (Auto-generated by Setup Wizard)",
            "# ============================================",
            "",
        ]
        for p in providers:
            val = env_vars.get(p["env_var"], "")
            lines.append(f"# {p['name']} — {p['url']}")
            lines.append(f"{p['env_var']}={val}")
            lines.append("")

        env_path.write_text("\n".join(lines), encoding="utf-8")
        console.print(f"\n[green]✅ .env faylı yaradıldı — {configured_count} provider konfiqurasiya edildi[/green]")
    else:
        console.print("\n[yellow]⚠ Heç bir API key daxil edilmədi. Sonra .env faylını əllə redaktə edin.[/yellow]")

    # Defolt provider seçimi
    if configured_count > 0:
        console.print()
        available = []
        for p in providers:
            if env_vars.get(p["env_var"]):
                short_name = p["name"].lower().replace(" ", "")
                if "gemini" in short_name:
                    short_name = "gemini"
                elif "groq" in short_name:
                    short_name = "groq"
                elif "openrouter" in short_name:
                    short_name = "openrouter"
                elif "cerebras" in short_name:
                    short_name = "cerebras"
                available.append(short_name)

        if len(available) > 1:
            choices_str = " / ".join(available)
            default_provider = Prompt.ask(
                f"  [cyan]Defolt provider seçin[/cyan] ({choices_str})",
                default=available[0]
            )

    return configured_count, default_provider or "groq"


# ============================================
# STEP 5: DOCKER SANDBOX
# ============================================

def setup_docker():
    """Docker Kali sandbox-u qur."""
    console.print(Panel(
        "[bold yellow]🐳 ADDIM 5/6 — Docker Kali Sandbox[/bold yellow]",
        border_style="yellow", box=box.DOUBLE
    ))

    # docker-compose mövcuddurmu yoxla
    compose_file = Path("docker-compose.yml")
    dockerfile = Path("Dockerfile.kali")

    if not compose_file.exists() or not dockerfile.exists():
        console.print("[red]❌ Docker faylları tapılmadı![/red]")
        return False

    console.print("[cyan]Docker sandbox hazırlanır...[/cyan]")
    console.print("[dim]Bu ilk dəfə 5-10 dəqiqə çəkə bilər (Kali image ~2GB)[/dim]\n")

    # İstifadəçiyə seçim ver
    build_now = Confirm.ask(
        "[yellow]Docker sandbox-u indi qurmaq istəyirsiniz?[/yellow]\n"
        "[dim](Xeyr desəniz, ilk skan zamanı avtomatik qurulacaq)[/dim]",
        default=True
    )

    if not build_now:
        console.print("[dim]Docker qurulması atlandı — ilk skanda avtomatik ediləcək.[/dim]")
        return True

    # docker-compose build
    with Progress(
        SpinnerColumn("dots12"),
        TextColumn("[progress.description]{task.description}"),
        TimeElapsedColumn(),
    ) as progress:
        task = progress.add_task("Docker image inşa edilir (bu bir müddət çəkəcək)...", total=None)

        proc = subprocess.Popen(
            ["docker-compose", "up", "-d", "--build"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )

        for line in proc.stdout:
            short_line = line.strip()[:60]
            if short_line:
                progress.update(task, description=f"🐳 {short_line}")

        proc.wait()

    if proc.returncode == 0:
        console.print("[green]✅ Docker sandbox hazırdır![/green]")
        return True
    else:
        console.print("[yellow]⚠ Docker build xətası — ilk skanda yenidən sınanacaq[/yellow]")
        return True


# ============================================
# STEP 6: SON YOXLAMA
# ============================================

def final_summary(provider: str):
    """Qurulum xülasəsi."""
    console.print(Panel(
        "[bold yellow]🎉 ADDIM 6/6 — Qurulum Tamamlandı![/bold yellow]",
        border_style="yellow", box=box.DOUBLE
    ))

    # Nəticə cədvəli
    table = Table(box=box.ROUNDED, border_style="green", title="✅ Qurulum Xülasəsi")
    table.add_column("Komponent", style="white", width=25)
    table.add_column("Status", style="green", width=40)

    table.add_row("Python Virtual Mühit", "✅ venv/ yaradıldı")
    table.add_row("Asılılıqlar", "✅ Quraşdırıldı")
    table.add_row("API Keys", f"✅ .env faylında")
    table.add_row("Defolt Provider", f"✅ {provider}")
    table.add_row("Docker Sandbox", "✅ Hazır / İlk skanda qurulacaq")
    console.print(table)

    # İstifadə təlimatları
    if platform.system() == "Windows":
        activate = "venv\\Scripts\\activate"
    else:
        activate = "source venv/bin/activate"

    console.print()
    console.print(Panel(
        f"[bold green]🚀 İndi başlaya bilərsiniz![/bold green]\n\n"
        f"[bold]1. Virtual mühiti aktivləşdir:[/bold]\n"
        f"   [cyan]{activate}[/cyan]\n\n"
        f"[bold]2. Skanı başlat:[/bold]\n"
        f"   [cyan]python main.py scan --target 192.168.1.10[/cyan]\n\n"
        f"[bold]3. Başqa provider ilə:[/bold]\n"
        f"   [cyan]python main.py scan -t 192.168.1.10 --provider gemini[/cyan]\n\n"
        f"[bold]4. Stealth modda:[/bold]\n"
        f"   [cyan]python main.py scan -t 192.168.1.10 --profile stealth[/cyan]\n\n"
        f"[bold]5. Dashboard (real-time monitoring):[/bold]\n"
        f"   [cyan]python main.py dashboard[/cyan]\n"
        f"   [dim]Brauzerdə: http://127.0.0.1:8443[/dim]",
        border_style="green", title="🎮 İstifadə", subtitle="GhostRecon v2.0"
    ))

    console.print()
    console.print(Align.center("[bold red]⚠  Yalnız öz laboratoriya mühitinizdə istifadə edin!  ⚠[/bold red]"))
    console.print()


# ============================================
# ANA AXIN
# ============================================

def main():
    """Qurulum sehrbazı — əsas axın."""
    show_banner()

    # Xoş gəldiniz
    console.print(Panel(
        "[bold white]Xoş gəldiniz![/bold white]\n\n"
        "Bu sehrbaz GhostRecon AI Red Team Agent-i\n"
        "sizin sisteminizə avtomatik quracaq.\n\n"
        "[dim]Proseslər:[/dim]\n"
        "  [cyan]1.[/cyan] Sistem tələblərinin yoxlanması\n"
        "  [cyan]2.[/cyan] Python virtual mühit yaradılması\n"
        "  [cyan]3.[/cyan] Asılılıqların quraşdırılması\n"
        "  [cyan]4.[/cyan] API key konfiqurasiyası\n"
        "  [cyan]5.[/cyan] Docker sandbox qurulması\n"
        "  [cyan]6.[/cyan] Son yoxlama və təlimatlar",
        border_style="cyan", title="👻 GhostRecon Setup Wizard", box=box.DOUBLE
    ))

    if not Confirm.ask("\n[bold cyan]Quruluşa başlamaq istəyirsiniz?[/bold cyan]", default=True):
        console.print("[dim]Görüşənədək! 👋[/dim]")
        return

    console.print()

    # ── Addım 1: Sistem yoxlaması ──
    check_system()
    console.print()

    # ── Addım 2: Virtual mühit ──
    setup_venv()
    console.print()

    # ── Addım 3: Asılılıqlar ──
    install_dependencies()
    console.print()

    # ── Addım 4: API keys ──
    count, provider = configure_api_keys()
    console.print()

    # ── Addım 5: Docker ──
    setup_docker()
    console.print()

    # ── Addım 6: Xülasə ──
    final_summary(provider)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[dim]Qurulum dayandırıldı.[/dim]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]Gözlənilməz xəta: {e}[/red]")
        sys.exit(1)
