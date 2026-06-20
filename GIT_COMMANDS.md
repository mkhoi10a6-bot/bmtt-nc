# Lệnh Git/GitHub cần chạy trên máy thi

Thay `HoVaTen_MSSV` bằng thông tin thật, không dùng dấu và khoảng trắng.

## 1. Khởi tạo repository và nhánh

```bash
git init -b main
git add .gitignore README.md requirements.txt ui_common.py launcher.py
git commit -m "chore: initialize Lab06 Python project"
git switch -c lab06
```

## 2. Commit riêng từng câu

```bash
git add network_capture.py tests/test_network_tools.py
git commit -m "feat: implement 6.6.3 network capture"

git add port_scanner.py
git commit -m "feat: implement 6.6.4 TCP port scanner"

git add transposition_cipher.py transposition_ui.py tests/test_crypto.py
git commit -m "feat: add Transposition cipher UI"

git add ecc_crypto.py ecc_ui.py
git commit -m "feat: add ECC ECIES encryption UI"

git add BaoCao_Lab06_MayLe.docx tools/build_report.py GIT_COMMANDS.md
git commit -m "docs: add odd-machine Lab06 report"
```

## 3. Tạo private repo, push và mở PR

Nếu máy đã đăng nhập GitHub CLI (`gh auth login`):

```bash
gh repo create HoVaTen_MSSV_Lab06 --private --source=. --remote=origin
git push -u origin main
git push -u origin lab06
gh pr create --base main --head lab06 --title "Hoàn thành LAB06 máy lẻ" --body "Network Capture, Port Scanner, Transposition và ECC."
```

Sau khi kiểm tra PR:

```bash
gh pr merge --merge --delete-branch
git switch main
git pull
```

Chụp `git log --oneline --decorate --all` và trang PR ở trạng thái **Merged** để đưa vào báo cáo.

