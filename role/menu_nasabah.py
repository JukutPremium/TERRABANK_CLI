from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt

console = Console()


def halaman_nasabah(user):
    """Menu NASABAH. Mengembalikan "logout" atau "keluar" ke main.py."""
    while True:
        console.clear()
        console.print(
            Panel.fit(
                f"Halo, [bold cyan]{escape(user['nama_lengkap'])}[/] (NASABAH)\n\n"
                "[1] Fitur Menu (segera diisi)\n"
                "[9] Logout\n"
                "[0] Keluar",
                title="[bold]Menu NASABAH[/]",
                border_style="cyan",
            )
        )
        pilihan = Prompt.ask("Pilih menu", choices=["1", "9", "0"])

        if pilihan == "1":
            console.print("[yellow]Fitur menu belum diisi.[/]")
            Prompt.ask("[dim]Tekan Enter untuk kembali[/]", default="")
        elif pilihan == "9":
            return "logout"
        else:
            return "keluar"