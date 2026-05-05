from __future__ import annotations

import time
from collections.abc import Iterable

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

BANNER = r"""
   .---.        _          _ _ ____                      
  /  _  \  ___ | |__   ___| | / ___|  ___ ___  _ __   ___ 
  | (_) | / __|| '_ \ / _ \ | \___ \ / __/ _ \| '_ \ / _ \
  \  _  / \__ \| | | |  __/ | |___) | (_| (_) | |_) |  __/
   `-+-'  |___/|_| |_|\___|_|_|____/ \___\___/| .__/ \___|
     |                                         |_|          
  .--+--.    roots in logs. signal in evidence. local only.
  |  |  |    /\/\ timeline canopy /\/\ command rings /\/\
  '  '  '    authorized operator documentation
"""

ROOTS = [
    r"     .-.        .-.        .-.        .-.     ",
    r"   .'   '.____.'   '.____.'   '.____.'   '.   ",
    r"  /  log   ->   note   ->  proof  -> report \ ",
    r"  \___.---.____.---.____.---.____.---._____/ ",
    r"      \|/        \|/        \|/        \|/     ",
]

CANOPY = [
    r"        /\                 /\                 /\        ",
    r"   ____/  \____       ____/  \____       ____/  \____   ",
    r"  / logs  notes\_____/ proof report\_____/ scope time \  ",
    r"  \____   ____/     \____   ____/     \____   ____/  ",
    r"       \_/               \_/               \_/        ",
]

SCAN_FRAMES = [
    r"[|] /roots/ indexing evidence",
    r"[/] -vines- threading timestamps",
    r"[-] \canopy\ sorting operator notes",
    r"[\] |rings| sealing local timeline",
]


def print_banner(console: Console) -> None:
    text = Text(BANNER, style="bold green")
    console.print(Panel(text, border_style="green", padding=(0, 1)))


def print_roots(console: Console) -> None:
    for line in ROOTS:
        console.print(f"[green]{line}[/green]")


def print_canopy(console: Console) -> None:
    for line in CANOPY:
        console.print(f"[green]{line}[/green]")


def animate_scan(console: Console, message: str, *, cycles: int = 1, delay: float = 0.06) -> None:
    if not console.is_terminal:
        return
    frames: Iterable[str] = SCAN_FRAMES * cycles
    for frame in frames:
        console.print(f"\r[green]{frame}[/green] [dim]{message}[/dim]", end="")
        time.sleep(delay)
    console.print("\r" + " " * 86 + "\r", end="")
