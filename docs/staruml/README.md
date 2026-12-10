# Bộ file sơ đồ StarUML (`.mdj`) – AI Learning Platform

Thư mục này chứa toàn bộ **11 sơ đồ** (nằm trong **9 file `.mdj` tách riêng** và **1 file tổng hợp**) ở định dạng **`.mdj` chuẩn của StarUML** (có sẵn tọa độ hình vẽ `ownedViews`, mở trực tiếp bằng **File → Open...** kể cả ở Viewer Mode).

## 1. File dự án tổng hợp (đủ toàn bộ sơ đồ trong 1 file)
- `AI-Learning-Platform.mdj`

## 2. Bộ 9 file `.mdj` tách riêng từng sơ đồ

| File | Loại sơ đồ | Ghi chú đối chiếu mã nguồn |
|---|---|---|
| `01_usecase.mdj` | Sơ đồ Use Case tổng quát | Bao gồm Người đăng kí mới, Học viên, Quản trị viên (`role = 'admin'`, CLI) và Dịch vụ LLM |
| `02_class.mdj` | Sơ đồ lớp thực thể (10 bảng) | Đầy đủ thuộc tính khớp `database/schema.sql` |
| `03_activity.mdj` | Sơ đồ hoạt động kiểm soát trình tự & Quiz | Có bước kiểm tra JWT, khóa 403, quiz 20 phút và cập nhật `progress` (`>= 70%`) |
| `04_state_machine.mdj` | Sơ đồ trạng thái tiến độ học tập (2 sơ đồ) | Tách rõ `lesson_progress` và `progress` theo enum thực tế (không hạ trạng thái) |
| `05_sequence.mdj` | Sơ đồ tuần tự (2 sơ đồ) | (1) Đăng nhập & Học bài; (2) Hỏi đáp AI & Nộp Quiz |
| `06_component.mdj` | Sơ đồ thành phần (Component Diagram) | Có ghi chú mô-đun trực quan hóa chưa tích hợp vào `Lesson.jsx` |
| `07_deployment.mdj` | Sơ đồ triển khai (Deployment Diagram) | Phản ánh Vite `:5173` proxy `/api` sang Express `:5000` |
| `08_erd.mdj` | Sơ đồ thực thể kết hợp 10 bảng (ERD) | Đầy đủ 10 bảng, PK/FK/UK và 15 quan hệ khóa ngoại |
| `09_class_controller.mdj` | Sơ đồ lớp tầng điều khiển & dịch vụ | Middleware, Routes, 6 Controllers, `LessonSequenceService`, `LessonSequenceUtils`, `LlmService` |

## 3. Ảnh xem trước (`preview/`)
Thư mục `docs/staruml/preview/` lưu ảnh PNG dựng trực tiếp từ dữ liệu `.mdj` sau khi kiểm tra không chồng khối, không cắt đường nối và không đè nhãn.
