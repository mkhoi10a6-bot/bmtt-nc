"""Trình quét cổng TCP có giao diện, chỉ dùng cho hệ thống được phép."""

from __future__ import annotations

import concurrent.futures
import socket
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from ui_common import configure_theme, header


COMMON_SERVICES = {20: "FTP-data", 21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 3306: "MySQL", 5432: "PostgreSQL", 6379: "Redis", 8000: "HTTP-alt", 8080: "HTTP-proxy"}


def scan_port(host: str, port: int, timeout: float = 0.35) -> tuple[int, str] | None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        if sock.connect_ex((host, port)) == 0:
            try:
                service = socket.getservbyport(port, "tcp")
            except OSError:
                service = COMMON_SERVICES.get(port, "unknown")
            return port, service
    return None


def main() -> None:
    root = tk.Tk()
    root.title("Câu 02.4 - Port Scanner")
    root.geometry("850x650")
    configure_theme(root)
    body = ttk.Frame(root, padding=22)
    body.pack(fill="both", expand=True)
    header(body, "TCP PORT SCANNER", "Chỉ quét máy/hệ thống bạn sở hữu hoặc đã được cấp phép").pack(fill="x", pady=(0, 16))

    controls = ttk.LabelFrame(body, text="Phạm vi quét", padding=12)
    controls.pack(fill="x")
    host_var = tk.StringVar(value="127.0.0.1")
    start_var = tk.StringVar(value="1")
    end_var = tk.StringVar(value="1024")
    ttk.Label(controls, text="Host/IP").grid(row=0, column=0, sticky="w")
    ttk.Entry(controls, textvariable=host_var, width=28).grid(row=1, column=0, padx=(0, 10), sticky="ew")
    ttk.Label(controls, text="Cổng đầu").grid(row=0, column=1, sticky="w")
    ttk.Entry(controls, textvariable=start_var, width=10).grid(row=1, column=1, padx=(0, 10))
    ttk.Label(controls, text="Cổng cuối").grid(row=0, column=2, sticky="w")
    ttk.Entry(controls, textvariable=end_var, width=10).grid(row=1, column=2, padx=(0, 10))
    controls.columnconfigure(0, weight=1)

    columns = ("port", "state", "service")
    tree = ttk.Treeview(body, columns=columns, show="headings")
    for name, label, width in (("port", "Cổng", 100), ("state", "Trạng thái", 140), ("service", "Dịch vụ", 360)):
        tree.heading(name, text=label)
        tree.column(name, width=width, anchor="center" if name != "service" else "w")
    tree.pack(fill="both", expand=True, pady=14)
    status = tk.StringVar(value="Sẵn sàng")
    stop_event = threading.Event()

    def validate() -> tuple[str, int, int] | None:
        try:
            host = socket.gethostbyname(host_var.get().strip())
            first, last = int(start_var.get()), int(end_var.get())
            if not (1 <= first <= last <= 65535):
                raise ValueError
            if last - first + 1 > 10000:
                messagebox.showwarning("Phạm vi quá lớn", "Mỗi lần quét tối đa 10.000 cổng.")
                return None
            return host, first, last
        except (ValueError, socket.gaierror):
            messagebox.showerror("Dữ liệu không hợp lệ", "Kiểm tra host và phạm vi cổng (1–65535).")
            return None

    def start_scan() -> None:
        values = validate()
        if not values:
            return
        host, first, last = values
        tree.delete(*tree.get_children())
        stop_event.clear()
        scan_button.config(state="disabled")
        status.set(f"Đang quét {host}: {first}–{last}...")

        def worker() -> None:
            found = 0
            with concurrent.futures.ThreadPoolExecutor(max_workers=120) as pool:
                futures = {pool.submit(scan_port, host, port): port for port in range(first, last + 1)}
                for future in concurrent.futures.as_completed(futures):
                    if stop_event.is_set():
                        for pending in futures:
                            pending.cancel()
                        break
                    result = future.result()
                    if result:
                        found += 1
                        port, service = result
                        root.after(0, lambda p=port, s=service: tree.insert("", "end", values=(p, "OPEN", s)))
            root.after(0, lambda: finish(found))

        threading.Thread(target=worker, daemon=True).start()

    def finish(found: int) -> None:
        scan_button.config(state="normal")
        status.set("Đã dừng quét" if stop_event.is_set() else f"Hoàn tất — tìm thấy {found} cổng mở")

    scan_button = ttk.Button(controls, text="Bắt đầu quét", style="Primary.TButton", command=start_scan)
    scan_button.grid(row=0, column=3, rowspan=2, padx=(8, 4))
    ttk.Button(controls, text="Dừng", command=stop_event.set).grid(row=0, column=4, rowspan=2)
    ttk.Label(body, textvariable=status, style="Subtitle.TLabel").pack(anchor="w")
    root.mainloop()


if __name__ == "__main__":
    main()
