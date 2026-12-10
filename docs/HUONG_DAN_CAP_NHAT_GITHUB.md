# Hướng Dẫn Cập Nhật Dự Án Lên GitHub

Tài liệu này hướng dẫn quy trình cập nhật mã nguồn và tài liệu từ máy cục bộ (`d:\ai-learning-platform 2.0`) lên các kho GitHub đang liên kết:
- **Remote `origin`:** `https://github.com/bindecto513-lang/ai-learning-platform.git` (nhánh `main`)
- **Remote `khangngo`:** `https://github.com/bindecto513-lang/khangngo.github.git` (nhánh `ai-learning-platform`)

---

## 1. Quy trình chuẩn (4 bước)

Mở Terminal / PowerShell tại thư mục dự án (`d:\ai-learning-platform 2.0`) và chạy lần lượt các lệnh sau:

### Bước 1: Kiểm tra trạng thái hiện tại
```powershell
git status
```
Lệnh này cho biết những file nào vừa được thêm mới, chỉnh sửa hoặc xóa.

### Bước 2: Đồng bộ code mới nhất từ GitHub (nếu có)
```powershell
git pull origin main
```
> **Lưu ý:** Nếu bạn có thay đổi chưa commit mà `git pull` báo xung đột, hãy commit trước hoặc chạy `git stash`, sau đó `git pull origin main` rồi `git stash pop`.

### Bước 3: Đưa thay đổi vào staging và tạo commit
Thêm toàn bộ thay đổi:
```powershell
git add .
```
*(Hoặc chỉ thêm file cụ thể: `git add duong-dan/ten-file`)*

Tạo commit với thông điệp rõ ràng:
```powershell
git commit -m "feat: mo ta ngan gon noi dung vua cap nhat"
```
Gợi ý tiền tố commit:
- `feat:` thêm tính năng mới
- `fix:` sửa lỗi
- `docs:` cập nhật tài liệu, báo cáo
- `refactor:` tối ưu/sắp xếp lại code

### Bước 4: Đẩy lên GitHub
Đẩy lên kho chính (`origin`, nhánh `main`):
```powershell
git push origin main
```

Đẩy lên kho `khangngo.github` (remote `khangngo`, nhánh `ai-learning-platform` — giữ nguyên nhánh `main` hiện có trên kho đó):
```powershell
git push khangngo main:ai-learning-platform
```

---

## 2. Một số lệnh kiểm tra hữu ích

- Xem lịch sử 5 commit gần nhất:
  ```powershell
  git log -n 5 --oneline
  ```
- Kiểm tra remote đang liên kết:
  ```powershell
  git remote -v
  ```
- Xem sự khác biệt chưa commit:
  ```powershell
  git diff
  ```

---

## 3. Xử lý sự cố thường gặp

### Lỗi `rejected` / `non-fast-forward` khi `git push`
Nguyên nhân: Trên GitHub (`origin/main`) có commit mới mà máy bạn chưa kéo về.

Cách xử lý:
```powershell
git pull --rebase origin main
git push origin main
```
Nếu có xung đột (conflict) khi rebase: mở file bị đánh dấu `<<<<<<<`, chỉnh lại cho đúng, rồi chạy:
```powershell
git add .
git rebase --continue
git push origin main
```

### Lỡ thêm nhầm file không muốn commit (trước khi `git commit`)
```powershell
git reset HEAD duong-dan/ten-file
```

### Muốn bỏ thay đổi chưa commit ở một file
```powershell
git checkout -- duong-dan/ten-file
```

---

## 4. Lưu ý bảo mật & vệ sinh repo

- Không đẩy các file chứa mật khẩu/API key (như `.env`, `*.key`) hoặc thư mục nặng tự sinh (`node_modules/`, `dist/`, `.venv/`).
- Kiểm tra kỹ kết quả của `git status` trước khi chạy `git add .`. Nếu thấy file nhạy cảm xuất hiện, hãy bổ sung tên file đó vào `.gitignore` trước khi commit.
