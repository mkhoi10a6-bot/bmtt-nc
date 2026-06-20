"""Giao diện tạo khóa, mã hóa và giải mã ECC/ECIES."""

import tkinter as tk
from tkinter import ttk, messagebox

import ecc_crypto
from ui_common import configure_theme, header, set_text


def main() -> None:
    root = tk.Tk()
    root.title("Câu 04.2 - ECC / ECIES")
    root.geometry("980x880")
    configure_theme(root)
    body = ttk.Frame(root, padding=22)
    body.pack(fill="both", expand=True)
    header(body, "ECC / ECIES • SECP256K1", "Tạo cặp khóa, mã hóa lai và kiểm tra toàn vẹn bản mã").pack(fill="x", pady=(0, 14))

    keys = ttk.LabelFrame(body, text="Cặp khóa người nhận", padding=12)
    keys.pack(fill="x")
    private_var = tk.StringVar()
    public_var = tk.StringVar()
    ttk.Label(keys, text="Khóa bí mật (hex)").grid(row=0, column=0, sticky="w")
    ttk.Entry(keys, textvariable=private_var, show="•", font=("Menlo", 9)).grid(row=0, column=1, sticky="ew", padx=8, pady=3)
    ttk.Label(keys, text="Khóa công khai (x || y)").grid(row=1, column=0, sticky="w")
    ttk.Entry(keys, textvariable=public_var, font=("Menlo", 8)).grid(row=1, column=1, sticky="ew", padx=8, pady=3)
    keys.columnconfigure(1, weight=1)

    def generate() -> None:
        private, public = ecc_crypto.generate_keypair()
        private_var.set(private)
        public_var.set(public)
        status.set("Đã tạo cặp khóa mới")

    ttk.Button(keys, text="Tạo cặp khóa", style="Primary.TButton", command=generate).grid(row=0, column=2, rowspan=2, padx=(4, 0))

    panes = ttk.Panedwindow(body, orient="vertical")
    panes.pack(fill="both", expand=True, pady=14)
    top = ttk.Frame(panes)
    bottom = ttk.Frame(panes)
    panes.add(top, weight=1)
    panes.add(bottom, weight=1)
    ttk.Label(top, text="Dữ liệu đầu vào").pack(anchor="w")
    source = tk.Text(top, height=10, wrap="word", font=("Arial", 11), relief="solid", borderwidth=1)
    source.pack(fill="both", expand=True, pady=(5, 8))
    source.insert("1.0", "Thực hành bảo mật thông tin nâng cao - HUTECH")
    ttk.Label(bottom, text="Kết quả").pack(anchor="w")
    result = tk.Text(bottom, height=10, wrap="word", font=("Menlo", 9), relief="solid", borderwidth=1)
    result.pack(fill="both", expand=True, pady=(5, 8))

    signature_frame = ttk.LabelFrame(body, text="Chữ ký số ECDSA (r, s)", padding=8)
    signature_frame.pack(fill="x", pady=(0, 10))
    signature = tk.Text(signature_frame, height=3, wrap="word", font=("Menlo", 8), relief="solid", borderwidth=1)
    signature.pack(fill="x")

    actions = ttk.Frame(body)
    actions.pack(fill="x")
    status = tk.StringVar(value="Sẵn sàng")

    def perform(operation, key: str) -> None:
        try:
            set_text(result, operation(source.get("1.0", "end-1c"), key))
            status.set("Thao tác thành công")
        except ValueError as exc:
            status.set("Thao tác thất bại")
            messagebox.showerror("Lỗi ECC", str(exc))

    def swap() -> None:
        set_text(source, result.get("1.0", "end-1c"))
        result.delete("1.0", "end")
        status.set("Đã chuyển kết quả lên ô đầu vào")

    def sign_message() -> None:
        try:
            value = ecc_crypto.sign(source.get("1.0", "end-1c"), private_var.get())
            set_text(signature, value)
            status.set("Đã ký dữ liệu bằng khóa bí mật")
        except ValueError as exc:
            messagebox.showerror("Lỗi chữ ký ECC", str(exc))

    def verify_signature() -> None:
        valid = ecc_crypto.verify(
            source.get("1.0", "end-1c"),
            signature.get("1.0", "end-1c"),
            public_var.get(),
        )
        status.set("Chữ ký hợp lệ" if valid else "Chữ ký không hợp lệ")
        if valid:
            messagebox.showinfo("Xác minh ECC", "Chữ ký hợp lệ")
        else:
            messagebox.showwarning("Xác minh ECC", "Chữ ký không hợp lệ hoặc dữ liệu đã thay đổi")

    ttk.Button(actions, text="Mã hóa bằng khóa công khai", style="Primary.TButton", command=lambda: perform(ecc_crypto.encrypt, public_var.get())).pack(side="left")
    ttk.Button(actions, text="Giải mã bằng khóa bí mật", command=lambda: perform(ecc_crypto.decrypt, private_var.get())).pack(side="left", padx=8)
    ttk.Button(actions, text="Đưa kết quả lên", command=swap).pack(side="left")
    ttk.Button(actions, text="Ký", command=sign_message).pack(side="left", padx=(8, 0))
    ttk.Button(actions, text="Xác minh", command=verify_signature).pack(side="left", padx=8)
    ttk.Label(actions, textvariable=status, style="Subtitle.TLabel").pack(side="right")
    generate()
    root.mainloop()


if __name__ == "__main__":
    main()
