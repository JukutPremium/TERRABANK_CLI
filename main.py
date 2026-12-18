from role import menu_admin, menu_cs, menu_nasabah
from database.koneksi import catat_log
from rich.console import Console, Group
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt
from rich.align import Align
from rich.text import Text

import keamanan


console = Console()

HALAMAN_ROLE = {
    "admin": menu_admin.halaman_admin,
    "cs": menu_cs.halaman_cs,
    "nasabah": menu_nasabah.halaman_nasabah,
}

BANNER_BESAR = r"""
 _____ _____ ____  ____      _    ____    _    _   _ _  __
|_   _| ____|  _ \|  _ \    / \  | __ )  / \  | \ | | |/ /
  | | |  _| | |_) | |_) |  / _ \ |  _ \ / _ \ |  \| | ' /
  | | | |___|  _ <|  _ <  / ___ \| |_) / ___ \| |\  | . \
  |_| |_____|_| \_\_| \_\/_/   \_\____/_/   \_\_| \_|_|\_\
"""

BANNER_KECIL = r"""
 _____ ___ ___ ___    _   ___   _   _  _ _  __
|_   _| __| _ \ _ \  /_\ | _ ) /_\ | \| | |/ /
  | | | _||   /   / / _ \| _ \/ _ \| .` | ' <
  |_| |___|_|_\_|_\/_/ \_\___/_/ \_\_|\_|_|\_\
"""

WARNA_BANNER = ["bright_yellow"]


def buat_banner():
    lebar = console.width
    if lebar >= 74:
        seni = BANNER_BESAR
    elif lebar >= 60:
        seni = BANNER_KECIL
    else:
        seni = None  

    logo = Text()
    if seni:
        for i, baris in enumerate(seni.strip("\n").splitlines()):
            warna = WARNA_BANNER[i % len(WARNA_BANNER)]
            logo.append(baris + "\n", style=f"bold {warna}")
        logo.rstrip()
    else:
        logo.append("T E R R A B A N K", style="bold yellow")

    return Group(
        Align.center(logo),
        Align.center(Text("Digital Banking System", style="dim")),
        Text(""),
        Align.center(Text("LOGIN SISTEM", style="bold green")),
    )


def halaman_login():
    while True:
        console.clear()

        console.print(
            Panel(
                buat_banner(),
                border_style="yellow",
                padding=(1, 4),
            )
        )

        username = Prompt.ask("Username").strip()
        password = Prompt.ask("Password", password=True)

        if not username or not password:
            console.print()
            console.print(
                Panel(
                    "[bold red]Username dan password wajib diisi![/]",
                    border_style="red",
                )
            )
            console.print()
            Prompt.ask("[dim]Tekan Enter untuk mencoba kembali[/]", default="")
            console.clear()
            continue

        user = keamanan.cek_login(username, password)

        if user is None:
            console.print("[bold red]Error:[/] username atau password salah")
            Prompt.ask("[dim]Tekan Enter untuk mencoba kembali[/]", default="")
            continue

        if user["status"] != "aktif":
            console.print("[bold red]Akses ditolak:[/] akun tidak aktif.")
            Prompt.ask("[dim]Tekan Enter untuk mencoba kembali[/]", default="")
            continue

        return user


def main():
    while True:
        try:
            user = halaman_login()

            role = str(user["role"]).lower()

            halaman = HALAMAN_ROLE.get(role)

            if halaman is None:
                console.print(
                    f"[bold red]Role tidak dikenali:[/] {escape(role)}"
                )
                Prompt.ask(
                    "[dim]Tekan Enter untuk kembali ke login[/]",
                    default=""
                )
                continue

            catat_log(
                user["id_user"],
                f"Login sebagai {role}"
            )

            aksi = halaman(user)

            if aksi == "logout":
                catat_log(
                    user["id_user"],
                    "Logout dari sistem"
                )

                console.print("[green]Berhasil logout[/]")
                continue

            elif aksi == "keluar":
                catat_log(
                    user["id_user"],
                    "Keluar dari aplikasi"
                )

                console.print("Sampai jumpa!")
                break

        except KeyboardInterrupt:
            console.print("\nSampai jumpa!")
            break

        except Exception as e:
            console.print(
                f"[bold red]Terjadi kesalahan:[/] {escape(str(e))}"
            )
            Prompt.ask(
                "[dim]Tekan Enter untuk kembali ke login[/]",
                default=""
            )



if __name__ == "__main__":
    main()