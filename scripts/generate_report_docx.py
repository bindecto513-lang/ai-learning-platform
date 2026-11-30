import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def create_report():
    doc = Document()

    # Set standard margins (1 inch)
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

    # Title
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after = Pt(4)
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = title_p.add_run("BÁO CÁO KỸ THUẬT DỰ ÁN\n")
    r_sub.font.size = Pt(12)
    r_sub.font.bold = True
    r_sub.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)

    r_title = title_p.add_run("HỆ THỐNG AI LEARNING PLATFORM (BYTE // CPP)")
    r_title.font.size = Pt(20)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)

    desc_p = doc.add_paragraph()
    desc_p.paragraph_format.space_after = Pt(16)
    desc_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_desc = desc_p.add_run("Khảo sát kiến trúc, ảnh chụp thực tế và liệt kê chức năng chính của bộ ba: Database – Backend – Frontend")
    r_desc.font.size = Pt(11)
    r_desc.font.italic = True
    r_desc.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

    # Meta Table
    meta_table = doc.add_table(rows=2, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_table.autofit = False

    meta_data = [
        [("Dự án:", "Website Hỗ trợ Học Lập trình C++ Tích hợp Trí tuệ Nhân tạo"), ("Phiên bản:", "2.0 (Active Localhost)")],
        [("Môi trường:", "Windows 11 / Node.js 24 / XAMPP MySQL / React Vite"), ("Thời gian xuất:", "Tháng 11 / 2026")]
    ]

    for r_idx, row in enumerate(meta_data):
        for c_idx, (label, val) in enumerate(row):
            cell = meta_table.cell(r_idx, c_idx)
            cell.width = Inches(3.3)
            set_cell_background(cell, "F1F5F9")
            set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            rl = p.add_run(label + " ")
            rl.font.bold = True
            rl.font.size = Pt(9.5)
            rl.font.color.rgb = RGBColor(0x37, 0x41, 0x51)
            rv = p.add_run(val)
            rv.font.size = Pt(9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    def add_heading_1(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(16)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
        run = h.add_run(text)
        run.font.size = Pt(14)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
        return h

    def add_heading_2(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        run = h.add_run(text)
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)
        return h

    def add_caption(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(10)
        run = p.add_run(text)
        run.font.size = Pt(9.5)
        run.font.italic = True
        run.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

    def add_image_if_exists(rel_path, caption):
        full_path = os.path.join(r"d:\ai-learning-platform 2.0", rel_path)
        if os.path.exists(full_path):
            img_p = doc.add_paragraph()
            img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            img_p.paragraph_format.space_before = Pt(8)
            img_p.paragraph_format.space_after = Pt(2)
            run = img_p.add_run()
            run.add_picture(full_path, width=Inches(6.2))
            add_caption(caption)
        else:
            p = doc.add_paragraph(f"[Ảnh chụp: {rel_path} không tìm thấy]")
            p.paragraph_format.space_after = Pt(6)

    # ==================== PHẦN 1 ====================
    add_heading_1("I. TỔNG QUAN KIẾN TRÚC HỆ THỐNG")
    p_intro = doc.add_paragraph(
        "Dự án 'AI Learning Platform' (thương hiệu BYTE // CPP) được thiết kế theo kiến trúc 3 tầng (3-Tier Architecture) hiện đại kết hợp Trợ lý Trí tuệ Nhân tạo (AI LLM Integration). Hệ thống nhằm mục tiêu cung cấp giải pháp học lý thuyết lập trình C++ tương tác từ con số 0, kết hợp giải đáp thắc mắc thông minh theo thời gian thực."
    )
    p_intro.paragraph_format.space_after = Pt(6)

    # Bảng tổng hợp công nghệ
    t_summary = doc.add_table(rows=4, cols=3)
    t_summary.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_summary.autofit = False

    headers = ["Phân hệ", "Công nghệ chính", "Địa chỉ / Cổng truy cập"]
    for i, h in enumerate(headers):
        cell = t_summary.cell(0, i)
        set_cell_background(cell, "1E3A8A")
        set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    t_data = [
        ("1. Database", "MySQL Server 8.x / MariaDB, phpMyAdmin\nQuản lý 8 bảng, lưu trữ 52 bài học, 400+ câu hỏi", "Host: localhost:3306\nphpMyAdmin: http://localhost/phpmyadmin/"),
        ("2. Backend", "Node.js (v24), Express 4.21, MySQL2 Pool, JWT, Helmet, Rate Limit, NVIDIA Nemotron LLM API", "Base URL: http://localhost:5000\nAPI Endpoints: /api/..."),
        ("3. Frontend", "React 18, Vite 6, React Router 6, Axios, Recharts, KaTeX, React Markdown, CSS Modules", "Web App: http://localhost:5173/")
    ]

    col_widths = [Inches(1.5), Inches(2.8), Inches(2.3)]
    for r_idx, row_values in enumerate(t_data, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_values):
            cell = t_summary.cell(r_idx, c_idx)
            cell.width = col_widths[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # ==================== PHẦN 2 ====================
    add_heading_1("II. PHÂN HỆ DATABASE (CƠ SỞ DỮ LIỆU)")
    p_db = doc.add_paragraph(
        "Cơ sở dữ liệu của dự án có tên 'AI_Learning_Platform' sử dụng hệ quản trị MySQL (chạy trong bộ giải pháp XAMPP tại cổng 3306). Hệ thống được chuẩn hóa chuẩn utf8mb4_unicode_ci để hỗ trợ tiếng Việt toàn diện, bao gồm 8 bảng dữ liệu quan hệ được khởi tạo và nạp dữ liệu tự động bằng các kịch bản mã nguồn JavaScript (setup-db.js, seed-lessons.js, seed-quizzes.js)."
    )
    p_db.paragraph_format.space_after = Pt(6)

    add_heading_2("1. Ảnh chụp thực tế phân hệ Database")
    add_image_if_exists("docs/screenshots/01_database_phpmyadmin.png", "Hình 1: Cấu trúc 8 bảng và tổng số bản ghi của Database AI_Learning_Platform trên phpMyAdmin")
    add_image_if_exists("docs/screenshots/01b_database_chapters_data.png", "Hình 2: Dữ liệu thực tế 7 chương học lập trình C++ trong bảng 'chapters'")

    add_heading_2("2. Chi tiết và Chức năng chính của từng Bảng dữ liệu")

    tables_info = [
        ("users", "Quản lý người dùng", "Lưu trữ thông tin tài khoản đăng ký gồm username, email, mật khẩu đã băm (password_hash qua thuật toán bcrypt với salt round = 10) và quyền hạn (role: 'student' hoặc 'admin'). Đảm bảo an toàn danh tính và bảo mật xác thực."),
        ("chapters", "Nội dung chương học", "Lưu trữ thông tin 7 chương học lập trình C++ chuẩn (Tổng quan, Cấu trúc điều khiển, Mảng, Chuỗi, Con trỏ & Hàm, Struct, Tập tin) cùng mô tả tóm tắt và chỉ số thứ tự (order_index)."),
        ("lessons", "Bài học chi tiết", "Lưu trữ 52 bài học chi tiết của toàn bộ giáo trình. Cột 'content' có kiểu MEDIUMTEXT chứa nội dung lý thuyết định dạng Markdown phong phú, ví dụ code C++, ghi chú giải thích được đồng bộ từ kho tài liệu."),
        ("lesson_progress", "Tiến độ từng bài học", "Ghi nhận trạng thái hoàn thành ('in_progress' hoặc 'completed') của từng học viên theo từng bài học cụ thể. Có ràng buộc khóa ngoại (user_id, lesson_id) để đảm bảo tính toàn vẹn dữ liệu."),
        ("lesson_questions", "Câu hỏi tương tác theo bài", "Lưu trữ 205 câu hỏi tương tác nhanh gắn liền với mỗi bài học. Dữ liệu các phương án trắc nghiệm được lưu dạng JSON (options), đáp án đúng (correct_answer) và giải thích chi tiết (explanation)."),
        ("progress", "Tổng quan tiến độ chương", "Lưu trữ tỷ lệ phần trăm và trạng thái hoàn thành chung của người dùng theo từng chương học, phục vụ việc vẽ biểu đồ và hiển thị tiến trình trên Dashboard."),
        ("questions", "Ngân hàng câu hỏi Quiz", "Chứa 210 câu hỏi trắc nghiệm đánh giá năng lực cuối mỗi chương học để kiểm tra mức độ tiếp thu kiến thức của học viên trước khi chuyển sang chương tiếp theo."),
        ("quiz_results", "Lịch sử và Điểm thi", "Lưu kết quả các lần làm bài kiểm tra: điểm số đạt được, tổng số câu đúng/sai, thời gian nộp bài của sinh viên, hỗ trợ theo dõi sự tiến bộ theo thời gian.")
    ]

    t_db = doc.add_table(rows=len(tables_info) + 1, cols=3)
    t_db.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_db.autofit = False

    h_db = ["Tên Bảng (Table)", "Chức năng", "Mô tả chi tiết"]
    for i, h in enumerate(h_db):
        cell = t_db.cell(0, i)
        set_cell_background(cell, "1E3A8A")
        set_cell_margins(cell, top=100, bottom=100, left=100, right=100)
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    widths_db = [Inches(1.5), Inches(1.8), Inches(3.3)]
    for r_idx, (tname, tfunc, tdesc) in enumerate(tables_info, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate([tname, tfunc, tdesc]):
            cell = t_db.cell(r_idx, c_idx)
            cell.width = widths_db[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(9.5)
            if c_idx == 0:
                r.font.bold = True
                r.font.name = 'Consolas'

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # ==================== PHẦN 3 ====================
    add_heading_1("III. PHÂN HỆ BACKEND (MÁY CHỦ REST API)")
    p_be = doc.add_paragraph(
        "Phân hệ Backend được xây dựng trên nền tảng Node.js (ES Modules) kết hợp framework Express 4.x, đóng vai trò xử lý toàn bộ logic nghiệp vụ, điều phối dữ liệu từ MySQL và giao tiếp với mô hình ngôn ngữ lớn (NVIDIA Nemotron LLM API). Máy chủ lắng nghe tại cổng 5000 với cơ chế giám sát mã nguồn tự động qua nodemon."
    )
    p_be.paragraph_format.space_after = Pt(6)

    add_heading_2("1. Ảnh chụp thực tế phân hệ Backend")
    add_image_if_exists("docs/screenshots/04b_backend_service_overview.png", "Hình 3: Bảng điều khiển kiến trúc REST API, các module chính và kết nối cơ sở dữ liệu")
    add_image_if_exists("docs/screenshots/04_backend_api_chapters.png", "Hình 4: Kết quả trả về thực tế dưới định dạng JSON từ Endpoint API /api/chapters")

    add_heading_2("2. Các Chức năng chính của Phân hệ Backend")

    be_features = [
        ("Xác thực & Phân quyền (Authentication & Authorization)", 
         "• Module: /api/auth (Login, Register, Profile, Token verification).\n"
         "• Cơ chế: Cấp phát JWT (JSON Web Token) có thời hạn 7 ngày, giải mã và xác thực qua middleware 'requireAuth'.\n"
         "• Bảo mật mật khẩu: Sử dụng thư viện bcryptjs để băm mật khẩu 1 chiều trước khi lưu vào DB."),
        
        ("Quản lý Nội dung Giáo trình C++ (Curriculum Service)",
         "• Module: /api/chapters (Chapters & Lessons).\n"
         "• Cung cấp API trả về danh mục 7 chương học, chi tiết 52 bài học và nội dung Markdown C++.\n"
         "• Truy xuất tối ưu qua kết nối Connection Pool (mysql2/promise) với 10 kết nối đồng thời."),

        ("Hệ thống Trắc nghiệm & Chấm điểm Tự động (Quiz & Assessment)",
         "• Module: /api/quiz & /api/questions.\n"
         "• Cung cấp bộ câu hỏi trắc nghiệm tương tác theo từng bài học và đề kiểm tra tổng hợp theo chương.\n"
         "• Tự động đối soát đáp án, tính điểm, ghi nhận số lần làm bài và lưu kết quả vào bảng quiz_results."),

        ("Kiểm soát Lộ trình & Lưu trữ Tiến độ (Progress Tracking & Guards)",
         "• Module: /api/progress.\n"
         "• Ghi nhận tiến độ học tập: Đánh dấu bài học hoàn thành, tính toán tỷ lệ % hoàn thành chương học và toàn khóa.\n"
         "• Cơ chế Sequence Guards: Kiểm soát thứ tự học, yêu cầu học viên hoàn thành bài học trước mới được mở bài tiếp theo (có chế độ xem trước Preview Mode cho tài khoản Admin)."),

        ("Tích hợp Trợ lý Trí tuệ Nhân tạo AI (LLM Service)",
         "• Module: /api/ai/ask & LLM Service.\n"
         "• Kết nối API mô hình NVIDIA Nemotron 120B (hoặc DeepSeek) thông qua OpenAI-compatible API.\n"
         "• Giải thích code C++, tìm và sửa lỗi cú pháp/logic, giải đáp thắc mắc lập trình theo đúng ngữ cảnh bài học của sinh viên."),

        ("Bảo mật & Kiểm soát Tải (Security & Rate Limiting)",
         "• Thư viện Helmet: Tự động thiết lập các HTTP headers bảo mật (chống XSS, clickjacking, sniffing).\n"
         "• CORS Middleware: Giới hạn chỉ cho phép Frontend (http://localhost:5173) gọi tài nguyên API.\n"
         "• Express Rate Limit: Giới hạn 300 request/15 phút đối với API thông thường và 20 request/phút đối với API AI để chống lạm dụng chi phí.")
    ]

    for title, desc in be_features:
        p_f = doc.add_paragraph()
        p_f.paragraph_format.space_before = Pt(4)
        p_f.paragraph_format.space_after = Pt(4)
        r_title = p_f.add_run(f"✦ {title}\n")
        r_title.font.bold = True
        r_title.font.size = Pt(10.5)
        r_title.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
        r_desc = p_f.add_run(desc)
        r_desc.font.size = Pt(9.5)
        r_desc.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # ==================== PHẦN 4 ====================
    add_heading_1("IV. PHÂN HỆ FRONTEND (GIAO DIỆN NGƯỜI DÙNG)")
    p_fe = doc.add_paragraph(
        "Phân hệ Frontend được xây dựng bằng React 18 và bộ công cụ xây dựng Vite 6, áp dụng thiết kế Single Page Application (SPA) thông qua React Router 6. Giao diện được tối ưu hóa cho trải nghiệm học lập trình với phong cách đồ họa hiện đại, trực quan, hỗ trợ trình bày mã nguồn có đánh số dòng và hiển thị công thức toán học KaTeX."
    )
    p_fe.paragraph_format.space_after = Pt(6)

    add_heading_2("1. Ảnh chụp thực tế các màn hình chính của Frontend")
    add_image_if_exists("docs/screenshots/02_frontend_home.png", "Hình 5: Trang chủ (Home) - Giới thiệu nền tảng học lý thuyết C++ từ con số 0 với trình xem trước mã nguồn")
    add_image_if_exists("docs/screenshots/02b_frontend_chapters_list.png", "Hình 6: Trang Lộ trình (Chapters List) - Danh sách 7 chương học, hiển thị trạng thái hoàn thành và chương đang học")
    add_image_if_exists("docs/screenshots/02c_frontend_lesson_view.png", "Hình 7: Màn hình Bài học chi tiết (Lesson View) - Lý thuyết Markdown, phân cấp bài giảng và nút kích hoạt Trợ lý AI")
    add_image_if_exists("docs/screenshots/02d_frontend_dashboard.png", "Hình 8: Bảng điều khiển học tập cá nhân (Dashboard) - Thống kê tiến độ %, số chương đã học và bài trắc nghiệm")

    add_heading_2("2. Các Chức năng chính của Phân hệ Frontend")

    fe_features = [
        ("Trang chủ & Giới thiệu Nền tảng (Landing Page)",
         "• Banner trực quan 'Học lý thuyết C++ từ con số 0' với giao diện phong cách developer (Byte CPP).\n"
         "• Component xem trước mã nguồn C++ tương tác (Code Preview Box C++17) hiển thị cú pháp và kết quả đầu ra.\n"
         "• Nút kêu gọi hành động (CTA) 'Bắt đầu học' và 'Xem lộ trình' hướng dẫn người dùng đăng nhập hoặc xem tổng quan khóa học."),

        ("Đăng ký & Đăng nhập (Authentication Pages)",
         "• Form đăng nhập và đăng ký tài khoản với kiểm tra tính hợp lệ dữ liệu ngay tại client (client-side validation).\n"
         "• Quản lý trạng thái phiên đăng nhập toàn cục thông qua React Context (AuthContext) và lưu trữ JWT token trong localStorage.\n"
         "• Điều hướng bảo vệ (Protected Routes): Tự động chuyển hướng về trang /login nếu người dùng chưa xác thực."),

        ("Lộ trình & Danh sách Chương học (Curriculum Explorer)",
         "• Hiển thị trực quan 7 chương học theo dạng thẻ (Card UI) với badge trạng thái: 'Đã hoàn thành', 'Đang học', 'Chưa học'.\n"
         "• Banner nhắc nhở 'Bạn đang học' giúp sinh viên nhanh chóng bấm 'Tiếp tục học' ngay từ nơi đã dừng lại.\n"
         "• Tích hợp tính năng mở khóa toàn bộ bài học (Preview Mode) dành riêng cho tài khoản quản trị viên (Admin)."),

        ("Trình đọc Bài học & Trình bày Mã nguồn (Rich Lesson Reader)",
         "• Hiển thị nội dung bài học Markdown phong phú (sử dụng react-markdown, remark-gfm, rehype-katex).\n"
         "• Khung hiển thị code C++ chuyên nghiệp với tiêu đề file, icon ngôn ngữ và định dạng màu sắc dễ đọc.\n"
         "• Thanh điều hướng bài học bên trái (Sidebar) cho phép chuyển đổi nhanh giữa 11 bài học trong chương.\n"
         "• Câu hỏi củng cố kiến thức tương tác (Checkpoints) trực tiếp ngay cuối mỗi bài đọc."),

        ("Trợ lý AI Tutor Trực tuyến (Floating AI Assistant)",
         "• Nút bấm kích hoạt AI cố định ở góc dưới bên phải màn hình bài học.\n"
         "• Hộp thoại chat thông minh: Sinh viên có thể đặt câu hỏi về đoạn code hoặc khái niệm chưa hiểu trong bài.\n"
         "• AI tự động nắm bắt bối cảnh bài học hiện tại để giải thích chi tiết, ngắn gọn và đưa ra ví dụ minh họa bằng C++."),

        ("Bảng điều khiển Học tập Cá nhân (Student Dashboard)",
         "• Thống kê tổng quan: Tỷ lệ hoàn thành khóa học (%), số chương đã học (X/7), số bài kiểm tra trắc nghiệm đã làm.\n"
         "• Thanh tiến độ (Progress Bar) trực quan giúp học viên theo dõi mức độ tiếp thu kiến thức.\n"
         "• Phím tắt dẫn nhanh vào bài học dở dang và danh sách điểm số các bài trắc nghiệm.")
    ]

    for title, desc in fe_features:
        p_f = doc.add_paragraph()
        p_f.paragraph_format.space_before = Pt(4)
        p_f.paragraph_format.space_after = Pt(4)
        r_title = p_f.add_run(f"✦ {title}\n")
        r_title.font.bold = True
        r_title.font.size = Pt(10.5)
        r_title.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
        r_desc = p_f.add_run(desc)
        r_desc.font.size = Pt(9.5)
        r_desc.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # ==================== PHẦN 5 ====================
    add_heading_1("V. THÔNG TIN TRUY CẬP VÀ VẬN HÀNH HỆ THỐNG")
    p_run = doc.add_paragraph(
        "Toàn bộ hệ thống hiện đang được triển khai và duy trì hoạt động trên máy cục bộ (Localhost). Các thành phần có thể truy cập qua các địa chỉ sau:"
    )
    p_run.paragraph_format.space_after = Pt(6)

    t_link = doc.add_table(rows=4, cols=3)
    t_link.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_link.autofit = False

    h_link = ["Thành phần", "URL / Cổng Kết Nối", "Mục đích sử dụng"]
    for i, h in enumerate(h_link):
        cell = t_link.cell(0, i)
        set_cell_background(cell, "1E3A8A")
        set_cell_margins(cell, top=100, bottom=100, left=100, right=100)
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    link_data = [
        ("Giao diện Frontend", "http://localhost:5173/", "Truy cập giao diện học tập của sinh viên, xem lý thuyết, lộ trình và tương tác với AI Tutor"),
        ("Máy chủ Backend API", "http://localhost:5000/\n(VD: /api/chapters)", "Cung cấp dữ liệu JSON, xử lý logic đăng nhập, chấm điểm và điều phối AI"),
        ("Quản lý Database", "http://localhost/phpmyadmin/\nMySQL: localhost:3306", "Quản lý cơ sở dữ liệu AI_Learning_Platform, xem bảng biểu, truy vấn SQL trực quan")
    ]

    widths_link = [Inches(1.8), Inches(2.3), Inches(2.9)]
    for r_idx, row_values in enumerate(link_data, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_values):
            cell = t_link.cell(r_idx, c_idx)
            cell.width = widths_link[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(9.5)

    # Footer note
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    p_footer = doc.add_paragraph()
    p_footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_foot = p_footer.add_run("Báo cáo được khởi tạo tự động bởi Trợ lý AI Antigravity — Hệ thống AI Learning Platform")
    r_foot.font.italic = True
    r_foot.font.size = Pt(9)
    r_foot.font.color.rgb = RGBColor(0x9C, 0xA3, 0xAF)

    output_path = r"d:\ai-learning-platform 2.0\Bao-cao-he-thong-Database-Frontend-Backend.docx"
    doc.save(output_path)
    print(f"Báo cáo Word đã được lưu tại: {output_path}")

if __name__ == "__main__":
    create_report()
