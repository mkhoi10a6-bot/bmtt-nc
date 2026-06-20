# LAB06 - Thực hành Bảo mật thông tin nâng cao (máy lẻ)

Chỉ gồm các câu dành cho **máy lẻ**:

- Câu 02.3 / 6.6.3: Network Capture
- Câu 02.4 / 6.6.4: Port Scanner
- Câu 03.2: Mã hóa và giải mã Transposition
- Câu 04.2: Mã hóa và giải mã ECC

## Cài đặt và chạy

```bash
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python launcher.py
```

Có thể chạy từng câu riêng:

```bash
python network_capture.py
python port_scanner.py
python transposition_ui.py
python ecc_ui.py
```

## Lưu ý

- Network Capture dùng Scapy. Trên macOS/Linux có thể phải chạy bằng quyền quản trị: `sudo .venv/bin/python network_capture.py`.
- Chỉ quét cổng trên máy/hệ thống bạn sở hữu hoặc đã được cho phép. Mặc định chương trình quét `127.0.0.1`.
- Chạy kiểm thử: `python -m unittest discover -s tests -v`.
- File `BaoCao_Lab06_MayLe.docx` là mẫu báo cáo; điền thông tin cá nhân và thay các khung ảnh bằng ảnh chụp kết quả thật.

