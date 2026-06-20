"""Tiện ích giao diện dùng chung cho các câu máy lẻ."""

import tkinter as tk
from tkinter import ttk


BG = "#f4f7fb"
CARD = "#ffffff"
PRIMARY = "#155eef"
TEXT = "#182230"
MUTED = "#667085"
SUCCESS = "#067647"
ERROR = "#b42318"


def configure_theme(root: tk.Tk) -> None:
    root.configure(bg=BG)
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")
    style.configure("TFrame", background=BG)
    style.configure("Card.TFrame", background=CARD)
    style.configure("TLabel", background=BG, foreground=TEXT, font=("Arial", 11))
    style.configure("Card.TLabel", background=CARD, foreground=TEXT, font=("Arial", 11))
    style.configure("Title.TLabel", background=BG, foreground=TEXT, font=("Arial", 22, "bold"))
    style.configure("Subtitle.TLabel", background=BG, foreground=MUTED, font=("Arial", 10))
    style.configure("TButton", font=("Arial", 10, "bold"), padding=(12, 8))
    style.configure("Primary.TButton", background=PRIMARY, foreground="white")
    style.map("Primary.TButton", background=[("active", "#004eeb")])
    style.configure("Treeview", rowheight=27, font=("Arial", 10))
    style.configure("Treeview.Heading", font=("Arial", 10, "bold"))


def header(parent: tk.Widget, title: str, subtitle: str) -> ttk.Frame:
    frame = ttk.Frame(parent)
    ttk.Label(frame, text=title, style="Title.TLabel").pack(anchor="w")
    ttk.Label(frame, text=subtitle, style="Subtitle.TLabel").pack(anchor="w", pady=(3, 0))
    return frame


def set_text(widget: tk.Text, value: str) -> None:
    widget.delete("1.0", "end")
    widget.insert("1.0", value)

