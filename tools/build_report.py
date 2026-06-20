"""Tạo mẫu báo cáo Word LAB06 máy lẻ."""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "BaoCao_Lab06_MayLe.docx"
BLUE = "155EEF"
DARK = "182230"
MUTED = "667085"
LIGHT = "F2F4F7"
GREEN = "067647"


def set_cell_width(cell, width_dxa: int) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths: list[int]) -> None:
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = OxmlElement("w:tblInd")
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_ind)
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            set_cell_width(cell, width)
            tc_pr = cell._tc.get_or_add_tcPr()
            margins = OxmlElement("w:tcMar")
            for edge, value in (("top", 80), ("bottom", 80), ("start", 120), ("end", 120)):
                item = OxmlElement(f"w:{edge}")
                item.set(qn("w:w"), str(value))
                item.set(qn("w:type"), "dxa")
                margins.append(item)
            tc_pr.append(margins)


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Trang ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    run._r.addnext(field)


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    tr_pr.append(repeat)


def apply_paragraph_border(paragraph, color=BLUE, size="10") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    for edge in ("top", "left", "bottom", "right"):
        border = OxmlElement(f"w:{edge}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), size)
        border.set(qn("w:space"), "8")
        border.set(qn("w:color"), color)
        borders.append(border)
    p_pr.append(borders)
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), "F8FAFC")
    p_pr.append(shading)


def screenshot_box(doc: Document, label: str, instruction: str) -> None:
    caption = doc.add_paragraph()
    caption.paragraph_format.space_before = Pt(8)
    caption.paragraph_format.space_after = Pt(5)
    caption.paragraph_format.keep_with_next = True
    run = caption.add_run(label)
    run.bold = True
    run.font.color.rgb = RGBColor.from_string(DARK)
    box = doc.add_paragraph()
    box.alignment = WD_ALIGN_PARAGRAPH.CENTER
    box.paragraph_format.space_before = Pt(0)
    box.paragraph_format.space_after = Pt(10)
    box.paragraph_format.keep_together = True
    apply_paragraph_border(box)
    box.add_run("\n\n\n[DÁN ẢNH CHỤP KẾT QUẢ TẠI ĐÂY]\n").bold = True
    detail = box.add_run(instruction)
    detail.italic = True
    detail.font.color.rgb = RGBColor.from_string(MUTED)
    box.add_run("\n\n\n")


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    doc.add_heading(text, level=level)


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text)
    p.paragraph_format.keep_together = True


def page_break(doc: Document) -> None:
    doc.add_page_break()


def build() -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = section.bottom_margin = Inches(1)
    section.left_margin = section.right_margin = Inches(1)
    section.header_distance = section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor.from_string(DARK)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25
    for style_name, size, color, before, after in (
        ("Heading 1", 16, BLUE, 18, 10),
        ("Heading 2", 13, BLUE, 14, 7),
        ("Heading 3", 12, "1F4D78", 10, 5),
    ):
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    header = section.header.paragraphs[0]
    header.text = "HUTECH  |  THỰC HÀNH BẢO MẬT THÔNG TIN NÂNG CAO"
    header.style = normal
    header.runs[0].font.size = Pt(9)
    header.runs[0].font.color.rgb = RGBColor.from_string(MUTED)
    add_page_number(section.footer.paragraphs[0])

    # Bìa — editorial_cover tối giản.
    doc.add_paragraph("\n\n")
    kicker = doc.add_paragraph("BÁO CÁO THỰC HÀNH")
    kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
    kicker.runs[0].font.size = Pt(12)
    kicker.runs[0].font.bold = True
    kicker.runs[0].font.color.rgb = RGBColor.from_string(BLUE)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(12)
    title.paragraph_format.space_after = Pt(8)
    run = title.add_run("BẢO MẬT THÔNG TIN NÂNG CAO")
    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(DARK)
    subtitle = doc.add_paragraph("LAB06 • PHẦN DÀNH CHO MÁY LẺ")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].font.size = Pt(15)
    subtitle.runs[0].font.bold = True
    subtitle.runs[0].font.color.rgb = RGBColor.from_string(GREEN)
    doc.add_paragraph("\n")
    for label, value in (("Họ và tên", "........................................................................"), ("MSSV", "........................................................................"), ("Lớp", "........................................................................"), ("Ngày thực hiện", "........................................................................")):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(1.0)
        p.paragraph_format.right_indent = Inches(0.8)
        p.paragraph_format.space_after = Pt(12)
        r = p.add_run(f"{label}: ")
        r.bold = True
        p.add_run(value)
    note = doc.add_paragraph("Phạm vi bài làm: Câu 02 ý 3–4, Câu 03 ý 2 và Câu 04 ý 2. Không thực hiện các ý dành cho máy chẵn.")
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    note.paragraph_format.space_before = Pt(24)
    note.runs[0].italic = True
    note.runs[0].font.color.rgb = RGBColor.from_string(MUTED)

    page_break(doc)
    add_heading(doc, "1. Nội dung và tự chấm điểm")
    add_body(doc, "Báo cáo này trình bày bốn chức năng đúng theo đề dành cho máy lẻ. Mỗi chức năng được tách thành tệp riêng để thuận tiện chạy thử và commit độc lập.")
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    headers = ("Nội dung", "Câu", "Điểm tối đa", "Tự chấm")
    for cell, text in zip(table.rows[0].cells, headers):
        cell.text = text
        shade(cell, LIGHT)
        for run in cell.paragraphs[0].runs:
            run.bold = True
    rows = (
        ("Network Capture", "02.3", "1,5", "........"),
        ("Port Scanner", "02.4", "1,5", "........"),
        ("Transposition UI", "03.2", "1,5", "........"),
        ("ECC UI", "04.2", "1,5", "........"),
        ("Git/GitHub và báo cáo", "01, 05, 06", "4,0", "........"),
        ("Tổng", "", "10,0", "........"),
    )
    for values in rows:
        cells = table.add_row().cells
        for cell, text in zip(cells, values):
            cell.text = text
    set_repeat_table_header(table.rows[0])
    set_table_geometry(table, [4200, 1560, 1800, 1800])
    add_heading(doc, "1.1 Cấu trúc mã nguồn", 2)
    add_body(doc, "launcher.py mở bốn ứng dụng; network_capture.py bắt gói tin; port_scanner.py quét TCP; transposition_cipher.py và ecc_crypto.py chứa thuật toán độc lập với giao diện; thư mục tests chứa kiểm thử tự động.")
    screenshot_box(doc, "Hình 1 — Kiểm thử tự động", "Chụp Terminal sau khi chạy: python -m unittest discover -s tests -v")

    page_break(doc)
    add_heading(doc, "2. Câu 02.3 — Network Capture")
    add_body(doc, "Chương trình dùng Scapy để bắt gói tin trên interface được chọn. Người dùng có thể nhập bộ lọc BPF, xem thời gian, địa chỉ nguồn/đích, giao thức, độ dài và thông tin cổng TCP/UDP hoặc loại ICMP. Kết quả có thể xuất ra CSV.")
    add_heading(doc, "Quy trình thực hiện", 2)
    add_body(doc, "Mở network_capture.py, chọn interface đang có lưu lượng, giữ bộ lọc “tcp or udp or icmp”, bấm Bắt đầu, tạo một ít lưu lượng mạng, sau đó bấm Dừng và Xuất CSV. Trên macOS/Linux có thể cần quyền quản trị.")
    screenshot_box(doc, "Hình 2 — Kết quả bắt gói tin", "Ảnh cần thấy giao diện, interface, bộ lọc và ít nhất vài dòng packet.")
    add_body(doc, "Nhận xét: ứng dụng phân loại được các gói TCP, UDP và ICMP; dữ liệu hiển thị theo thời gian thực và có thể lưu lại để phân tích.")

    page_break(doc)
    add_heading(doc, "3. Câu 02.4 — Port Scanner")
    add_body(doc, "Port Scanner thực hiện kết nối TCP song song bằng ThreadPoolExecutor. Chương trình phân giải host, kiểm tra phạm vi cổng hợp lệ, giới hạn tối đa 10.000 cổng mỗi lượt và chỉ hiển thị cổng OPEN cùng tên dịch vụ thường gặp.")
    add_heading(doc, "Quy trình thực hiện", 2)
    add_body(doc, "Chạy một dịch vụ cục bộ, ví dụ python -m http.server 8000. Trong Port Scanner nhập 127.0.0.1, phạm vi 7995–8005 rồi bấm Bắt đầu quét. Chỉ sử dụng với hệ thống thuộc sở hữu hoặc đã được cấp phép.")
    screenshot_box(doc, "Hình 3 — Cổng TCP mở", "Ảnh cần thấy host 127.0.0.1 và cổng 8000 ở trạng thái OPEN.")
    add_body(doc, "Nhận xét: kết quả cho biết dịch vụ đang lắng nghe trên máy thử nghiệm; cơ chế dừng cho phép kết thúc lượt quét đang chạy.")

    page_break(doc)
    add_heading(doc, "4. Câu 03.2 — Transposition Cipher")
    add_body(doc, "Thuật toán chuyển vị theo cột ghi bản rõ theo hàng và đọc các cột theo thứ tự sắp xếp của khóa. Thứ tự được ổn định theo vị trí nên hỗ trợ khóa có ký tự trùng. Giải mã tính đúng độ dài từng cột, không cần thêm ký tự đệm và bảo toàn khoảng trắng/Unicode.")
    add_heading(doc, "Dữ liệu minh họa", 2)
    add_body(doc, "Khóa: HUTECH. Bản rõ: “BAO MAT THONG TIN NANG CAO”. Sau khi mã hóa, bấm Đưa kết quả lên rồi Giải mã; kết quả phải trùng hoàn toàn bản rõ ban đầu.")
    screenshot_box(doc, "Hình 4 — Mã hóa Transposition", "Ảnh giao diện sau khi bấm Mã hóa, thấy khóa, bản rõ và bản mã.")
    screenshot_box(doc, "Hình 5 — Giải mã Transposition", "Ảnh giao diện sau khi bấm Giải mã, kết quả khôi phục đúng bản rõ.")

    page_break(doc)
    add_heading(doc, "5. Câu 04.2 — ECC / ECIES")
    add_body(doc, "Chương trình triển khai mã hóa lai ECIES trên đường cong secp256k1. ECC tạo bí mật chung từ khóa công khai người nhận và khóa bí mật tạm thời. SHA-256 sinh dòng khóa để che dữ liệu; HMAC-SHA256 xác thực bản mã. Gói kết quả gồm tên đường cong, điểm công khai tạm thời, ciphertext Base64 và tag.")
    add_heading(doc, "Quy trình thực hiện", 2)
    add_body(doc, "Bấm Tạo cặp khóa, nhập văn bản và bấm Mã hóa bằng khóa công khai. Chuyển gói kết quả lên ô đầu vào rồi bấm Giải mã bằng khóa bí mật. Nếu sửa bản mã hoặc dùng sai khóa, chương trình báo xác thực thất bại.")
    screenshot_box(doc, "Hình 6 — Tạo khóa và mã hóa ECC", "Ảnh cần thấy khóa công khai, dữ liệu đầu vào và gói JSON bản mã.")
    screenshot_box(doc, "Hình 7 — Giải mã ECC", "Ảnh cần thấy kết quả sau giải mã trùng đúng văn bản ban đầu.")

    page_break(doc)
    add_heading(doc, "6. Git/GitHub và kết luận")
    add_heading(doc, "Minh chứng quản lý phiên bản", 2)
    add_body(doc, "Repository đặt theo mẫu HoVaTen_MSSV_Lab06, tạo nhánh lab06 từ main. Mỗi câu được commit riêng; sau khi hoàn tất, push nhánh lab06, tạo Pull Request về main và merge.")
    screenshot_box(doc, "Hình 8 — Lịch sử commit trên nhánh lab06", "Chụp git log --oneline --decorate hoặc trang Commits trên GitHub.")
    screenshot_box(doc, "Hình 9 — Pull Request đã merge", "Chụp PR từ lab06 về main ở trạng thái Merged.")
    add_heading(doc, "Kết luận", 2)
    add_body(doc, "Bài thực hành đã xây dựng đủ bốn nội dung dành cho máy lẻ: bắt gói tin, quét cổng TCP, mã chuyển vị và mã hóa ECC. Các thuật toán mật mã có kiểm thử vòng đi-về và kiểm tra lỗi; các công cụ mạng có giới hạn, trạng thái và thông báo phù hợp để trình diễn an toàn trong môi trường thực hành.")

    core = doc.core_properties
    core.title = "Báo cáo LAB06 máy lẻ — Bảo mật thông tin nâng cao"
    core.subject = "Network Capture, Port Scanner, Transposition, ECC"
    core.author = "[Họ và tên sinh viên]"
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
