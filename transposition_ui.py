"""Giao diện mã hóa và giải mã Columnar Transposition."""

import tkinter as tk
from tkinter import ttk, messagebox

from transposition_cipher import decrypt, encrypt
from ui_common import configure_theme, header, set_text


def main() -> None:
    root = tk.Tk()
    root.title("Câu 03.2 - Transposition Cipher")
    root.geometry("820x650")
    configure_theme(root)
    body = ttk.Frame(root, padding=24)
    body.pack(fill="both", expand=True)
    header(body, "TRANSPOSITION CIPHER", "Mã hóa và giải mã chuyển vị theo cột").pack(fill="x", pady=(0, 18))

    key_row = ttk.Frame(body)
    key_row.pack(fill="x", pady=(0, 12))
    ttk.Label(key_row, text="Khóa:").pack(side="left")
    key = ttk.Entry(key_row, font=("Arial", 11))
    key.insert(0, "4")
    key.pack(side="left", fill="x", expand=True, padx=(8, 0))

    ttk.Label(body, text="Dữ liệu đầu vào").pack(anchor="w")
    source = tk.Text(body, height=9, wrap="word", font=("Arial", 11), relief="solid", borderwidth=1)
    source.pack(fill="both", expand=True, pady=(5, 12))
    source.insert("1.0", "BAO MAT THONG TIN NANG CAO")

    actions = ttk.Frame(body)
    actions.pack(fill="x", pady=(0, 12))
    ttk.Label(body, text="Kết quả").pack(anchor="w")
    result = tk.Text(body, height=9, wrap="word", font=("Arial", 11), relief="solid", borderwidth=1)
    result.pack(fill="both", expand=True, pady=(5, 12))
    status = tk.StringVar(value="Sẵn sàng")

    def run(operation) -> None:
        try:
            try:
                numeric_key = int(key.get().strip())
            except ValueError as exc:
                raise ValueError("Khóa phải là một số nguyên, ví dụ: 4") from exc
            value = operation(source.get("1.0", "end-1c"), numeric_key)
            set_text(result, value)
            status.set("Thành công")
        except ValueError as exc:
            messagebox.showwarning("Dữ liệu chưa hợp lệ", str(exc))

    def swap() -> None:
        set_text(source, result.get("1.0", "end-1c"))
        result.delete("1.0", "end")
        status.set("Đã chuyển kết quả lên ô đầu vào")

    ttk.Button(actions, text="Mã hóa", style="Primary.TButton", command=lambda: run(encrypt)).pack(side="left")
    ttk.Button(actions, text="Giải mã", command=lambda: run(decrypt)).pack(side="left", padx=8)
    ttk.Button(actions, text="Đưa kết quả lên", command=swap).pack(side="left")
    ttk.Button(actions, text="Xóa", command=lambda: (source.delete("1.0", "end"), result.delete("1.0", "end"))).pack(side="right")
    ttk.Label(body, textvariable=status, style="Subtitle.TLabel").pack(anchor="w")
    root.mainloop()


if __name__ == "__main__":
    main()
