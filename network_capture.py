"""Giao diện bắt gói tin bằng Scapy và xuất kết quả CSV."""

from __future__ import annotations

import csv
import threading
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox, filedialog

from ui_common import configure_theme, header

try:
    from scapy.all import IP, IPv6, TCP, UDP, ICMP, get_if_list, sniff
    SCAPY_ERROR = None
except ImportError as exc:
    SCAPY_ERROR = exc


def describe_packet(packet, number: int) -> tuple:
    """Chuyển một packet Scapy thành một dòng dữ liệu dễ hiển thị/xuất CSV."""
    if SCAPY_ERROR is not None:
        raise RuntimeError("Scapy chưa được cài đặt")
    source = destination = "—"
    if IP in packet:
        source, destination = packet[IP].src, packet[IP].dst
    elif IPv6 in packet:
        source, destination = packet[IPv6].src, packet[IPv6].dst
    if TCP in packet:
        protocol = "TCP"
        info = f"{packet[TCP].sport} → {packet[TCP].dport} flags={packet[TCP].flags}"
    elif UDP in packet:
        protocol = "UDP"
        info = f"{packet[UDP].sport} → {packet[UDP].dport}"
    elif ICMP in packet:
        protocol = "ICMP"
        info = f"type={packet[ICMP].type} code={packet[ICMP].code}"
    else:
        protocol = packet.lastlayer().name
        info = packet.summary()
    return (number, datetime.now().strftime("%H:%M:%S.%f")[:-3], source, destination, protocol, len(packet), info)


def main() -> None:
    root = tk.Tk()
    root.title("Câu 02.3 - Network Capture")
    root.geometry("1120x700")
    configure_theme(root)
    body = ttk.Frame(root, padding=20)
    body.pack(fill="both", expand=True)
    header(body, "NETWORK PACKET CAPTURE", "Bắt gói tin theo giao diện mạng và bộ lọc BPF").pack(fill="x", pady=(0, 14))

    controls = ttk.LabelFrame(body, text="Thiết lập", padding=10)
    controls.pack(fill="x")
    iface_var = tk.StringVar()
    filter_var = tk.StringVar(value="tcp or udp or icmp")
    interfaces = get_if_list() if SCAPY_ERROR is None else []
    if interfaces:
        iface_var.set(interfaces[0])
    ttk.Label(controls, text="Interface").grid(row=0, column=0, sticky="w")
    ttk.Combobox(controls, textvariable=iface_var, values=interfaces, width=22, state="readonly").grid(row=1, column=0, padx=(0, 10))
    ttk.Label(controls, text="Bộ lọc BPF (để trống = tất cả)").grid(row=0, column=1, sticky="w")
    ttk.Entry(controls, textvariable=filter_var).grid(row=1, column=1, sticky="ew", padx=(0, 10))
    controls.columnconfigure(1, weight=1)

    columns = ("no", "time", "src", "dst", "protocol", "length", "info")
    tree = ttk.Treeview(body, columns=columns, show="headings")
    specs = (("no", "#", 48), ("time", "Thời gian", 90), ("src", "Nguồn", 155), ("dst", "Đích", 155), ("protocol", "Giao thức", 85), ("length", "Độ dài", 70), ("info", "Thông tin", 390))
    for name, label, width in specs:
        tree.heading(name, text=label)
        tree.column(name, width=width, anchor="center" if name != "info" else "w")
    tree.pack(fill="both", expand=True, pady=12)
    records: list[tuple] = []
    stop_event = threading.Event()
    status = tk.StringVar(value="Sẵn sàng")

    def on_packet(packet) -> None:
        record = describe_packet(packet, len(records) + 1)
        records.append(record)
        root.after(0, lambda: (tree.insert("", "end", values=record), tree.yview_moveto(1)))

    def finish(error: str | None = None) -> None:
        start_button.config(state="normal")
        stop_button.config(state="disabled")
        status.set(f"Đã dừng — {len(records)} gói tin" if not error else "Không thể bắt gói")
        if error:
            messagebox.showerror("Lỗi Network Capture", error)

    def start() -> None:
        if SCAPY_ERROR:
            messagebox.showerror("Thiếu Scapy", "Chạy: pip install -r requirements.txt")
            return
        records.clear()
        tree.delete(*tree.get_children())
        stop_event.clear()
        start_button.config(state="disabled")
        stop_button.config(state="normal")
        status.set("Đang bắt gói tin...")

        def worker() -> None:
            try:
                sniff(iface=iface_var.get() or None, filter=filter_var.get().strip() or None, prn=on_packet, store=False, stop_filter=lambda _: stop_event.is_set())
                root.after(0, finish)
            except Exception as exc:  # Scapy trả lỗi hệ thống tùy nền tảng/quyền
                root.after(0, lambda: finish(f"{exc}\n\nHãy thử chạy chương trình bằng quyền quản trị."))

        threading.Thread(target=worker, daemon=True).start()

    def stop() -> None:
        stop_event.set()
        status.set("Đang chờ gói kế tiếp để dừng...")

    def export_csv() -> None:
        if not records:
            messagebox.showinfo("Chưa có dữ liệu", "Hãy bắt ít nhất một gói tin trước khi xuất.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")], initialfile="network_capture.csv")
        if path:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(["No", "Time", "Source", "Destination", "Protocol", "Length", "Info"])
                writer.writerows(records)
            status.set(f"Đã xuất {len(records)} gói tin")

    start_button = ttk.Button(controls, text="Bắt đầu", style="Primary.TButton", command=start)
    start_button.grid(row=0, column=2, rowspan=2, padx=4)
    stop_button = ttk.Button(controls, text="Dừng", command=stop, state="disabled")
    stop_button.grid(row=0, column=3, rowspan=2, padx=4)
    ttk.Button(controls, text="Xuất CSV", command=export_csv).grid(row=0, column=4, rowspan=2, padx=(4, 0))
    ttk.Label(body, textvariable=status, style="Subtitle.TLabel").pack(anchor="w")
    root.mainloop()


if __name__ == "__main__":
    main()
