"""Màn hình chọn bài thực hành dành cho máy lẻ."""

import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox

from ui_common import configure_theme, header


APPS = [
    ("Câu 02.3", "Network Capture", "network_capture.py"),
    ("Câu 02.4", "Port Scanner", "port_scanner.py"),
    ("Câu 03.2", "Transposition Cipher", "transposition_ui.py"),
    ("Câu 04.2", "ECC / ECIES", "ecc_ui.py"),
]


def main() -> None:
    root = tk.Tk()
    root.title("LAB06 - Máy lẻ")
    root.geometry("720x520")
    root.minsize(650, 480)
    configure_theme(root)

    body = ttk.Frame(root, padding=28)
    body.pack(fill="both", expand=True)
    header(body, "LAB06 • MÁY LẺ", "Thực hành Bảo mật thông tin nâng cao — HUTECH").pack(fill="x", pady=(0, 24))

    def launch(script: str) -> None:
        path = Path(__file__).with_name(script)
        try:
            subprocess.Popen([sys.executable, str(path)], cwd=path.parent)
        except OSError as exc:
            messagebox.showerror("Không thể mở ứng dụng", str(exc))

    for code, name, script in APPS:
        card = ttk.Frame(body, style="Card.TFrame", padding=18)
        card.pack(fill="x", pady=6)
        ttk.Label(card, text=code, style="Card.TLabel", width=12).pack(side="left")
        ttk.Label(card, text=name, style="Card.TLabel", font=("Arial", 12, "bold")).pack(side="left", padx=8)
        ttk.Button(card, text="Mở bài", style="Primary.TButton", command=lambda s=script: launch(s)).pack(side="right")

    ttk.Label(body, text="Chỉ chứa đúng các ý dành cho máy lẻ.", style="Subtitle.TLabel").pack(anchor="center", pady=(22, 0))
    root.mainloop()


if __name__ == "__main__":
    main()

