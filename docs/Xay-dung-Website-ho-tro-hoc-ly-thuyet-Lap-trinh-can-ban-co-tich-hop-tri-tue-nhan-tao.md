# Xây dựng Website hỗ trợ học lý thuyết Lập trình căn bản có tích hợp trí tuệ nhân tạo.

---

## MỤC LỤC

1. [Phần 1: Mô tả bài toán](#phần-1-mô-tả-bài-toán)
2. [Phần 2: Các mô hình phân tích hệ thống](#phần-2-các-mô-hình-phân-tích-hệ-thống)
3. [Phần 3: Các mô hình thiết kế hệ thống](#phần-3-các-mô-hình-thiết-kế-hệ-thống)

---

## PHẦN 1: MÔ TẢ BÀI TOÁN

### 1.1. Đặt vấn đề và bối cảnh

Người mới tự học lý thuyết lập trình căn bản (C++) thường gặp ba khó khăn chính: thiếu lộ trình học tập tuần tự có kiểm soát tiến độ; khó tự kiểm tra mức độ nắm vững kiến thức ngay sau từng bài học; và thiếu trợ giảng giải đáp thắc mắc kịp thời theo đúng ngữ cảnh bài đang học mà không làm lộ đáp án trắc nghiệm.

Hệ thống **Xây dựng Website hỗ trợ học lý thuyết Lập trình căn bản có tích hợp trí tuệ nhân tạo** giải quyết bài toán trên bằng nền tảng học tập trực tuyến 3 tầng (React + Vite, Node.js/Express, MySQL) kết nối dịch vụ mô hình ngôn ngữ lớn (LLM API).

### 1.2. Mục tiêu và phạm vi hệ thống

- **Giáo trình 7 chương C++ cơ bản:** Tổng quan ngôn ngữ C++; Các cấu trúc điều khiển; Dữ liệu kiểu mảng; Dữ liệu kiểu chuỗi; Con trỏ và hàm; Dữ liệu kiểu cấu trúc (`struct`); Dữ liệu kiểu tập tin (`fstream`).
- **Kiểm soát trình tự học & đánh giá:** Mỗi bài học có 2 câu hỏi kiểm tra nhanh (`lesson_questions`); học viên phải hoàn thành tuần tự các bài học trong chương mới được mở khóa bài kiểm tra tổng kết chương (`questions`, thời lượng 20 phút, đạt từ `70%` trở lên đánh dấu hoàn thành chương).
- **Trợ lý AI theo ngữ cảnh (`AskAI`):** Kết nối NVIDIA NIM LLM API đóng vai trò trợ giảng C++ cơ bản, giải thích ngắn gọn kèm ví dụ và không tiết lộ trực tiếp đáp án đúng khi đang làm quiz.

### 1.3. Các tác nhân tham gia hệ thống

| Tác nhân | Vai trò và phạm vi thao tác |
|---|---|
| **Người đăng kí mới** | Truy cập trang chủ, xem danh sách 7 chương học công khai, đăng ký tài khoản mới hoặc đăng nhập hệ thống. |
| **Học viên** | Đã xác thực JWT; đọc nội dung bài học Markdown/KaTeX, trả lời 2 câu hỏi kiểm tra nhanh cuối bài, làm bài Quiz cuối chương (20 phút), xem Dashboard tiến độ và hỏi đáp Trợ lý AI. |
| **Quản trị viên** | Tài khoản có `role = 'admin'`; được phép xem trước nội dung bỏ qua ràng buộc tuần tự và quản trị dữ liệu bài học/câu hỏi qua bộ script đồng bộ Markdown vào MySQL. |
| **Dịch vụ LLM (NVIDIA NIM)** | Hệ thống AI bên ngoài tiếp nhận prompt hệ thống kèm ngữ cảnh chương/câu quiz và trả về câu trả lời giải thích C++. |

### 1.4. Yêu cầu chức năng và phi chức năng

- **Yêu cầu chức năng:** (FR1) Đăng ký, đăng nhập và xác thực JWT; (FR2) Hiển thị 7 chương, danh sách bài học Markdown/KaTeX và câu hỏi tự kiểm tra; (FR3) Kiểm tra bài học, làm Quiz cuối chương, lưu lịch sử điểm; (FR4) Theo dõi tiến độ bài học, chương học trên Dashboard; (FR5) Hỏi đáp Trợ lý AI kèm ngữ cảnh và lưu lịch sử hội thoại.
- **Yêu cầu phi chức năng:** Bảo mật mật khẩu bằng `bcryptjs`, xác thực Bearer JWT (hạn 7 ngày), bảo vệ HTTP headers (`helmet`, `cors`), giới hạn lưu lượng (`300 req / 15 phút` cho `/api`, `20 req / phút` cho `/api/ai`), timeout LLM `60 giây`.

---

## PHẦN 2: CÁC MÔ HÌNH PHÂN TÍCH HỆ THỐNG

### 2.1. Sơ đồ Use Case tổng quát

![Sơ đồ Use Case tổng quát](staruml/preview/01_usecase.png)

#### Bảng đặc tả Sơ đồ Use Case

| Thành phần / Mã UC | Tác nhân tham gia | Mô tả ngắn gọn | Điều kiện & Kết quả |
|---|---|---|---|
| **UC01: Xem danh sách 7 chương học** | Người đăng kí mới, Học viên | Tải danh sách 7 chương C++ từ `GET /api/chapters`. | Không yêu cầu đăng nhập; hiển thị tổng quan lộ trình. |
| **UC02: Đăng ký / Đăng nhập (JWT)** | Người đăng kí mới | Gửi thông tin tại `/register` hoặc `/login`; mật khẩu băm `bcryptjs`. | Trả về token JWT và thông tin `user` lưu ở `localStorage`. |
| **UC03: Học bài (Markdown/KaTeX)** | Học viên | Mở `/lesson/:chapterId`, đọc bài giảng và cập nhật `in_progress`. | Yêu cầu hoàn thành bài trước mới mở được bài kế tiếp. |
| **UC04: Kiểm tra nhanh cuối bài (2 câu)** | Học viên | Trả lời đủ 2 câu hỏi qua `POST /api/quiz/check-lesson`. | Chấm điểm, trả giải thích và đánh dấu bài học `completed`. |
| **UC05: Làm bài Quiz tổng kết chương** | Học viên | Làm bài trong 20 phút, lưu nháp `localStorage`, nộp `POST /api/quiz/submit`. | Khóa `403` nếu chưa xong bài học; đạt `>= 70%` hoàn thành chương. |
| **UC06: Xem Dashboard tiến độ học tập** | Học viên | Tổng hợp tiến độ các chương và lịch sử điểm từ `/api/quiz/history`. | Hiển thị tỷ lệ hoàn thành và kết quả các lần thi. |
| **UC07: Hỏi Trợ lý AI theo ngữ cảnh** | Học viên, Dịch vụ LLM | Gửi câu hỏi kèm ngữ cảnh chương hoặc câu quiz qua `/api/ai/ask`. | Lưu cặp hỏi/đáp vào `ai_chat_history`, trả câu trả lời. |
| **UC08: Đánh giá AI (API, chưa có UI)** | Học viên | Gửi đánh giá `helpful`/`unhelpful` qua `POST /api/ai/feedback`. | API đã cài đặt ở Backend, hiện chưa gắn giao diện Frontend. |
| **UC09: Đồng bộ bài học & câu hỏi** | Quản trị viên | Nạp và cập nhật giáo trình Markdown vào MySQL qua CLI. | Cập nhật các bảng `chapters`, `lessons`, `lesson_questions`, `questions`. |
| **UC10: Xem trước nội dung (`role admin`)** | Quản trị viên | Truy cập bài học và quiz ở chế độ preview không bị chặn tuần tự. | Bỏ qua bước kiểm tra hoàn thành bài trước trên Backend. |

### 2.2. Sơ đồ hoạt động (Activity Diagram)

![Sơ đồ hoạt động kiểm soát trình tự & Quiz](staruml/preview/03_activity.png)

#### Bảng đặc tả Sơ đồ hoạt động

| Bước | Hoạt động / Điểm rẽ nhánh | Mô tả xử lý hệ thống |
|---|---|---|
| **1** | Truy cập `/quiz/:chapterId` | Kiểm tra token JWT ở Frontend và Backend (`requireAuth`). Nếu không hợp lệ, chuyển hướng về `/login`. |
| **2** | Gọi `GET /api/questions/chapter/:id` | Backend gọi `loadLessonSequence()` kiểm tra toàn bộ bài học trong chương đã `completed` hay chưa. |
| **3** | Nhánh chưa đủ điều kiện (`HTTP 403`) | Trả thông báo yêu cầu hoàn thành bài học tiên quyết và dừng luồng làm Quiz. |
| **4** | Nhánh đủ điều kiện (`HTTP 200`) | Hiển thị câu hỏi quiz (đếm ngược 20 phút), học viên làm bài và nhấn `POST /api/quiz/submit`. |
| **5** | Chấm điểm & Cập nhật tiến độ | Server đối chiếu `correct_answer`, lưu `quiz_results`, cập nhật `progress` thành `completed` nếu điểm `>= 70%`. |

### 2.3. Sơ đồ trạng thái (State Machine Diagram)

#### 2.3.1. Sơ đồ trạng thái tiến độ bài học (`lesson_progress`)

![Sơ đồ trạng thái tiến độ bài học](staruml/preview/04_state_machine_1.png)

#### 2.3.2. Sơ đồ trạng thái tiến độ chương học (`progress`)

![Sơ đồ trạng thái tiến độ chương học](staruml/preview/04_state_machine_2.png)

#### Bảng đặc tả Sơ đồ trạng thái

| Máy trạng thái | Trạng thái | Sự kiện chuyển trạng thái | Ràng buộc nghiệp vụ |
|---|---|---|---|
| **Bài học (`lesson_progress`)** | `Chưa học` → `in_progress` | Học viên mở bài học (`PUT /api/progress/lessons/:chapterId/:lessonId`). | Chỉ mở được khi các bài đứng trước đã `completed`. |
| **Bài học (`lesson_progress`)** | `in_progress` / `Chưa học` → `completed` | Gửi đủ 2 câu trả lời qua `POST /api/quiz/check-lesson`. | Khi đã `completed`, hệ thống giữ nguyên trạng thái, không hạ xuống. |
| **Chương (`progress`)** | `Chưa học` → `in_progress` | Học viên mở trang học chương (`PUT /api/progress/:chapterId`). | Khởi tạo bản ghi tiến độ chương cho học viên. |
| **Chương (`progress`)** | `in_progress` → `completed` | Nộp Quiz đạt `>= 70%` hoặc hoàn thành tất cả bài học trong chương. | Trạng thái `completed` được bảo toàn khi làm lại Quiz. |

---

## PHẦN 3: CÁC MÔ HÌNH THIẾT KẾ HỆ THỐNG

### 3.1. Thiết kế Cơ sở dữ liệu (ERD – 10 bảng)

![Sơ đồ thực thể kết hợp ERD 10 bảng](staruml/preview/08_erd.png)

#### Bảng đặc tả thực thể dữ liệu (`database/schema.sql`)

| STT | Bảng dữ liệu | Khóa chính & Khóa ngoại | Vai trò lưu trữ |
|---|---|---|---|
| **1** | `users` | `PK: user_id` (`UK: username, email`) | Lưu tài khoản người dùng (`role`: `student`, `admin`). |
| **2** | `chapters` | `PK: chapter_id` | Lưu danh mục 7 chương học theo `order_index`. |
| **3** | `lessons` | `PK: lesson_id`, `FK: chapter_id` (`UK: lesson_code`) | Lưu nội dung Markdown chi tiết của từng bài học. |
| **4** | `lesson_questions` | `PK: lesson_question_id`, `FK: lesson_id, chapter_id` | Lưu bộ câu hỏi kiểm tra nhanh gắn với mỗi bài học. |
| **5** | `questions` | `PK: question_id`, `FK: chapter_id` | Ngân hàng câu hỏi trắc nghiệm và code cuối chương (`easy/medium/hard`). |
| **6** | `lesson_progress` | `PK: lesson_progress_id`, `FK: user_id, lesson_id` | Theo dõi trạng thái học từng bài (`in_progress`, `completed`). |
| **7** | `progress` | `PK: progress_id`, `FK: user_id, chapter_id` | Theo dõi trạng thái hoàn thành từng chương (`not_started`, `in_progress`, `completed`). |
| **8** | `quiz_results` | `PK: result_id`, `FK: user_id, chapter_id` | Lưu điểm số, số câu đúng và JSON chi tiết bài làm `answers_detail`. |
| **9** | `ai_chat_history` | `PK: message_id`, `FK: user_id, chapter_id, lesson_id` | Lưu lịch sử hội thoại giữa học viên (`user`) và AI (`assistant`). |
| **10** | `ai_feedback` | `PK: feedback_id`, `FK: user_id, message_id` | Lưu đánh giá chất lượng câu trả lời AI (`helpful`, `unhelpful`). |

### 3.2. Sơ đồ lớp (Class Diagram)

#### 3.2.1. Sơ đồ lớp thực thể (10 bảng)

![Sơ đồ lớp thực thể 10 bảng](staruml/preview/02_class.png)

#### 3.2.2. Sơ đồ lớp tầng điều khiển & dịch vụ (`backend/src/`)

![Sơ đồ lớp tầng điều khiển và dịch vụ](staruml/preview/09_class_controller.png)

#### Bảng đặc tả Sơ đồ lớp

| Nhóm lớp | Các lớp thành phần | Nhiệm vụ & Quan hệ chính |
|---|---|---|
| **Lớp Thực thể** | `User`, `Chapter`, `Lesson`, `LessonQuestion`, `Question`, `LessonProgress`, `Progress`, `QuizResult`, `AiChatMessage`, `AiFeedback` | Ánh xạ 1-1 với 10 bảng MySQL; thể hiện bội số quan hệ (`1` ↔ `0..*`, `0..1` ↔ `0..*` ở `ai_chat_history`/`ai_feedback`). |
| **Middleware & Router** | `AuthMiddleware`, `Routes` | `Routes` ánh xạ 6 nhóm endpoint `/api/*` và áp dụng `requireAuth` / `requireAdmin` từ `AuthMiddleware`. |
| **Controllers** | `AuthController`, `ChaptersController`, `ProgressController`, `QuestionsController`, `QuizController`, `AiController` | Tiếp nhận HTTP request, kiểm tra dữ liệu đầu vào, điều phối truy vấn SQL và phản hồi JSON. |
| **Services & Utils** | `LessonSequenceService`, `LessonSequenceUtils`, `LlmService` | Tách biệt logic kiểm tra trình tự bài học (`loadLessonSequence`, `canAccessLesson`) và giao tiếp LLM (`askLLM`). |

### 3.3. Sơ đồ tuần tự (Sequence Diagram)

#### 3.3.1. Sơ đồ tuần tự: Đăng nhập và Học bài, kiểm tra nhanh

![Sơ đồ tuần tự Đăng nhập và Học bài](staruml/preview/05_sequence_1.png)

#### 3.3.2. Sơ đồ tuần tự: Hỏi đáp AI và Nộp bài Quiz

![Sơ đồ tuần tự Hỏi đáp AI và Nộp Quiz](staruml/preview/05_sequence_2.png)

#### Bảng đặc tả Sơ đồ tuần tự

| Kịch bản | Các đối tượng tham gia | Luồng tương tác cốt lõi |
|---|---|---|
| **Đăng nhập & Học bài** | Học viên, Giao diện React, Backend Express, CSDL MySQL | 1. Đăng nhập qua `/api/auth/login`, so khớp `bcrypt`, nhận JWT 7 ngày.<br>2. Tải chương & bài học, ghi nhận `in_progress` cho chương và bài đang mở.<br>3. Nộp 2 câu kiểm tra nhanh qua `/api/quiz/check-lesson` để nhận giải thích và chuyển bài sang `completed`. |
| **Hỏi đáp AI & Nộp Quiz** | Học viên, Giao diện React, Backend Express, CSDL MySQL, NVIDIA NIM LLM | 1. Gửi câu hỏi qua `/api/ai/ask`; Backend truy vấn ngữ cảnh (`chapters`/`questions`), gọi NVIDIA NIM, lọc thẻ `<think>`, lưu `ai_chat_history` và trả câu trả lời.<br>2. Nộp bài Quiz qua `/api/quiz/submit`; Backend kiểm tra điều kiện hoàn thành bài, chấm điểm từ `correct_answer`, lưu `quiz_results` và cập nhật `progress`. |

### 3.4. Sơ đồ thành phần (Component Diagram)

![Sơ đồ thành phần hệ thống](staruml/preview/06_component.png)

#### Bảng đặc tả Sơ đồ thành phần

| Thành phần | Tầng kiến trúc | Mô tả trách nhiệm |
|---|---|---|
| **Giao diện React SPA & Axios** | Frontend | Cung cấp các trang (`Home`, `ChapterList`, `Lesson`, `Quiz`, `Dashboard`, `Login`, `Register`) và component `AskAI`. |
| **Trực quan hóa (chưa dùng)** | Frontend | 5 component (`ArrayViz`, `LoopViz`, `RecursionViz`, `SortingViz`, `TreeGraphViz`) hiện ở dạng mô-đun sẵn có, chưa gắn vào `Lesson.jsx`. |
| **Middleware Bảo mật & JWT** | Backend | Áp dụng `helmet`, `cors`, `express-rate-limit` và xác thực JWT (`requireAuth`). |
| **Controllers Nghiệp vụ REST** | Backend | Cung cấp các nhóm API: `/api/auth`, `/api/chapters`, `/api/questions`, `/api/quiz`, `/api/progress`, `/api/ai`. |
| **Dịch vụ & Pool MySQL** | Backend | `LlmService` gọi NVIDIA NIM; `LessonSequenceService` kiểm soát thứ tự học; `mysql2` pool kết nối CSDL. |
| **Script Nạp dữ liệu Markdown** | Hạ tầng dữ liệu | Các script CLI (`setup-db.js`, `seed-lessons.js`, `set-role.js`) khởi tạo và đồng bộ dữ liệu giáo trình. |

### 3.5. Sơ đồ triển khai (Deployment Diagram)

![Sơ đồ triển khai hệ thống](staruml/preview/07_deployment.png)

#### Bảng đặc tả Sơ đồ triển khai

| Nút triển khai (Node) | Môi trường / Cổng | Vai trò & Giao thức kết nối |
|---|---|---|
| **Máy khách (Trình duyệt Web)** | Desktop / Mobile Browser | Chạy React SPA bundle; gửi HTTP request đến cổng `:5173` (cả trang web và `/api`). |
| **Máy chủ Frontend (Vite)** | Node.js 20+ (`:5173`) | Phục vụ giao diện React và proxy các đường dẫn `/api/*` sang Backend `:5000`. |
| **Máy chủ Backend (Express)** | Node.js 20+ (`:5000`) | Xử lý REST API, xác thực JWT, chấm bài và điều phối yêu cầu AI. |
| **Máy chủ CSDL (MySQL 8+)** | XAMPP / mysqld (`:3306`) | Lưu trữ cơ sở dữ liệu `AI_Learning_Platform` qua giao thức MySQL TCP `:3306`. |
| **Dịch vụ Cloud (NVIDIA NIM)** | `integrate.api.nvidia.com` (`:443`) | Tiếp nhận API `/v1/chat/completions` qua HTTPS TLS `:443` từ Backend. |

### 3.6. Giao diện thực tế của hệ thống

#### Bảng đặc tả các màn hình giao diện

| STT | Màn hình / Route | Quyền truy cập | Chức năng chính trên giao diện |
|---|---|---|---|
| **1** | Trang chủ (`/`) | Công khai | Giới thiệu tổng quan nền tảng học C++ tích hợp AI và điều hướng nhanh. |
| **2** | Danh sách chương (`/chapters`) | Công khai | Hiển thị 7 chương học C++, tiến độ hoàn thành và trạng thái khóa tuần tự. |
| **3** | Đăng nhập (`/login`) | Công khai | Form xác thực email, mật khẩu, nhận JWT và lưu phiên đăng nhập. |
| **4** | Bài học & Hỏi AI (`/lesson/:chapterId`) | Cần JWT | Hiển thị bài giảng Markdown/KaTeX, câu hỏi kiểm tra nhanh (2 câu) và khung `AskAI`. |
| **5** | Làm Quiz (`/quiz/:chapterId`) | Cần JWT | Hiển thị cảnh báo `403` nếu chưa học đủ bài, hoặc mở bài thi 20 phút kèm `AskAI`. |
| **6** | Bảng điều khiển (`/dashboard`) | Cần JWT | Thống kê tiến độ 7 chương, lịch sử điểm Quiz và khung `AskAI`. |

#### 3.6.1. Trang chủ (`/`)
![Trang chủ AI Learning Platform](screenshots/report/01_home.png)

#### 3.6.2. Danh sách 7 chương học (`/chapters`)
![Danh sách 7 chương học C++](screenshots/report/02_chapters.png)

#### 3.6.3. Trang đăng nhập (`/login`)
![Trang đăng nhập](screenshots/report/03_login.png)

#### 3.6.4. Trang bài học & Trợ lý AI (`/lesson/:chapterId`)
![Trang bài học và Hỏi AI](screenshots/report/04_lesson_ai.png)

#### 3.6.5. Trang Quiz với cơ chế kiểm soát điều kiện (`/quiz/:chapterId`)
![Trang Quiz kiểm soát điều kiện hoàn thành bài học](screenshots/report/05_quiz_gate.png)

#### 3.6.6. Trang Dashboard theo dõi tiến độ (`/dashboard`)
![Trang Dashboard tiến độ học tập](screenshots/report/06_dashboard.png)


