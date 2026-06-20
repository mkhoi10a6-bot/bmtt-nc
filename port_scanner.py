"""Port Scanner dùng Scapy TCP SYN theo đúng Lab 6.6.4 HUTECH."""

from __future__ import annotations

import socket
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from scapy.all import IP, TCP, RandShort, send, sr1

from ui_common import configure_theme, header


COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3389]
COMMON_SERVICES = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS",
    445: "SMB", 3389: "Remote Desktop",
}


def scan_port(target_ip: str, port: int, timeout: float = 1.0) -> tuple[int, str] | None:
    """Gửi TCP SYN; SYN-ACK nghĩa là cổng mở, sau đó gửi RST để đóng."""
    source_port = int(RandShort())
    response = sr1(
        IP(dst=target_ip) / TCP(sport=source_port, dport=port, flags="S"),
        timeout=timeout,
        verbose=0,
    )
    if response and response.haslayer(TCP) and int(response[TCP].flags) & 0x12 == 0x12:
        send(
            IP(dst=target_ip) / TCP(sport=source_port, dport=port, flags="R"),
            verbose=0,
        )
        return port, COMMON_SERVICES.get(port, "unknown")
    return None


def main() -> None:
    root = tk.Tk()
    root.title("Câu 02.4 - Port Scanner")
    root.geometry("850x650")
    configure_theme(root)
    body = ttk.Frame(root, padding=22)
    body.pack(fill="both", expand=True)
    header(body, "SCAPY TCP SYN PORT SCANNER", "Quét các cổng phổ biến theo Lab 6.6.4 — chỉ dùng trên hệ thống được phép").pack(fill="x", pady=(0, 16))

    controls = ttk.LabelFrame(body, text="Mục tiêu", padding=12)
    controls.pack(fill="x")
    host_var = tk.StringVar(value="127.0.0.1")
    ttk.Label(controls, text="Tên miền hoặc địa chỉ IP").grid(row=0, column=0, sticky="w")
    ttk.Entry(controls, textvariable=host_var, width=36).grid(row=1, column=0, padx=(0, 12), sticky="ew")
    ttk.Label(controls, text="Cổng phổ biến").grid(row=0, column=1, sticky="w")
    ttk.Label(controls, text=", ".join(map(str, COMMON_PORTS))).grid(row=1, column=1, sticky="w")
    controls.columnconfigure(0, weight=1)

    columns = ("port", "state", "service")
    tree = ttk.Treeview(body, columns=columns, show="headings")
    for name, label, width in (("port", "Cổng", 100), ("state", "Trạng thái", 140), ("service", "Dịch vụ", 360)):
        tree.heading(name, text=label)
        tree.column(name, width=width, anchor="center" if name != "service" else "w")
    tree.pack(fill="both", expand=True, pady=14)

    status = tk.StringVar(value="Sẵn sàng")
    stop_event = threading.Event()

    def start_scan() -> None:
        try:
            target_ip = socket.gethostbyname(host_var.get().strip())
        except socket.gaierror:
            messagebox.showerror("Mục tiêu không hợp lệ", "Không thể phân giải tên miền hoặc địa chỉ IP.")
            return
        tree.delete(*tree.get_children())
        stop_event.clear()
        scan_button.config(state="disabled")
        status.set(f"Đang gửi TCP SYN tới {target_ip}...")

        def worker() -> None:
            found = 0
            try:
                for port in COMMON_PORTS:
                    if stop_event.is_set():
                        break
                    result = scan_port(target_ip, port)
                    if result:
                        found += 1
                        open_port, service = result
                        root.after(0, lambda p=open_port, s=service: tree.insert("", "end", values=(p, "OPEN (SYN-ACK)", s)))
                root.after(0, lambda: finish(found, None))
            except PermissionError:
                root.after(0, lambda: finish(found, "Hãy mở VS Code/Terminal bằng quyền Administrator và cài Npcap."))
            except OSError as exc:
                root.after(0, lambda e=str(exc): finish(found, e))

        threading.Thread(target=worker, daemon=True).start()

    def finish(found: int, error: str | None) -> None:
        scan_button.config(state="normal")
        if error:
            status.set("Quét thất bại")
            messagebox.showerror("Lỗi Scapy", error)
        elif stop_event.is_set():
            status.set("Đã dừng quét")
        else:
            status.set(f"Hoàn tất — tìm thấy {found} cổng mở")

    scan_button = ttk.Button(controls, text="Quét cổng phổ biến", style="Primary.TButton", command=start_scan)
    scan_button.grid(row=0, column=2, rowspan=2, padx=(12, 4))
    ttk.Button(controls, text="Dừng", command=stop_event.set).grid(row=0, column=3, rowspan=2)
    ttk.Label(body, textvariable=status, style="Subtitle.TLabel").pack(anchor="w")
    root.mainloop()


if __name__ == "__main__":
    main()
