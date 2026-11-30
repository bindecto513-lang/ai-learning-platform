-- Tạo Database cho dự án (utf8mb4 để lưu tiếng Việt đầy đủ)
CREATE DATABASE IF NOT EXISTS AI_Learning_Platform
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE AI_Learning_Platform;

-- 1. Bảng users (Tài khoản người dùng)
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('student', 'admin') DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 2. Bảng chapters (Nội dung các chương học)
CREATE TABLE IF NOT EXISTS chapters (
    chapter_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    description TEXT,
    order_index INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 3. Bảng lessons (Bài học chi tiết, được nạp từ các file Markdown trong database/)
CREATE TABLE IF NOT EXISTS lessons (
    lesson_id INT AUTO_INCREMENT PRIMARY KEY,
    chapter_id INT NOT NULL,
    lesson_code VARCHAR(20) NOT NULL UNIQUE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    order_index INT NOT NULL,
    content MEDIUMTEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_lessons_chapter_order (chapter_id, order_index),
    FOREIGN KEY (chapter_id) REFERENCES chapters(chapter_id) ON DELETE CASCADE
);

-- 4. Bảng lesson_progress (Tiến độ học tập từng bài học)
CREATE TABLE IF NOT EXISTS lesson_progress (
    lesson_progress_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    lesson_id INT NOT NULL,
    status ENUM('in_progress', 'completed') NOT NULL DEFAULT 'in_progress',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE (user_id, lesson_id),
    INDEX idx_lesson_progress_lookup (user_id, status),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (lesson_id) REFERENCES lessons(lesson_id) ON DELETE CASCADE
);

-- 5. Bảng lesson_questions (Câu hỏi kiểm tra nhanh theo từng bài học)
CREATE TABLE IF NOT EXISTS lesson_questions (
    lesson_question_id INT AUTO_INCREMENT PRIMARY KEY,
    lesson_id INT NOT NULL,
    chapter_id INT NOT NULL,
    question_index INT NOT NULL,
    content TEXT NOT NULL,
    question_type VARCHAR(30) NOT NULL,
    options JSON,
    correct_answer TEXT NOT NULL,
    explanation TEXT,
    UNIQUE (lesson_id, question_index),
    INDEX idx_lesson_questions_lookup (lesson_id, chapter_id),
    FOREIGN KEY (lesson_id) REFERENCES lessons(lesson_id) ON DELETE CASCADE,
    FOREIGN KEY (chapter_id) REFERENCES chapters(chapter_id) ON DELETE CASCADE
);

-- 6. Bảng questions (Ngân hàng câu hỏi trắc nghiệm & code theo chương)
CREATE TABLE IF NOT EXISTS questions (
    question_id INT AUTO_INCREMENT PRIMARY KEY,
    chapter_id INT NOT NULL,
    content TEXT NOT NULL,
    question_type ENUM('multiple_choice', 'code') NOT NULL,
    options JSON, -- Lưu trữ các đáp án dưới dạng chuỗi JSON
    correct_answer TEXT NOT NULL,
    explanation TEXT,
    difficulty ENUM('easy', 'medium', 'hard') DEFAULT 'medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_questions_chapter (chapter_id),
    FOREIGN KEY (chapter_id) REFERENCES chapters(chapter_id) ON DELETE CASCADE
);

-- 7. Bảng quiz_results (Lưu kết quả làm bài trắc nghiệm của học viên)
CREATE TABLE IF NOT EXISTS quiz_results (
    result_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    chapter_id INT NOT NULL,
    score DECIMAL(5,2) NOT NULL,
    total_correct INT NOT NULL,
    total_questions INT NOT NULL,
    answers_detail JSON NULL,
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_quiz_results_user_chapter (user_id, chapter_id, completed_at),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (chapter_id) REFERENCES chapters(chapter_id) ON DELETE CASCADE
);

-- 8. Bảng progress (Theo dõi tiến độ học tập từng chương)
CREATE TABLE IF NOT EXISTS progress (
    progress_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    chapter_id INT NOT NULL,
    status ENUM('not_started', 'in_progress', 'completed') DEFAULT 'not_started',
    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_progress_user_status (user_id, status),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (chapter_id) REFERENCES chapters(chapter_id) ON DELETE CASCADE,
    UNIQUE (user_id, chapter_id)
);

-- 9. Bảng ai_chat_history (Lưu lịch sử hội thoại với Trợ lý AI)
CREATE TABLE IF NOT EXISTS ai_chat_history (
    message_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    chapter_id INT NULL,
    lesson_id INT NULL,
    role ENUM('user', 'assistant') NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ai_chat_user_lesson (user_id, lesson_id),
    INDEX idx_ai_chat_user_chapter (user_id, chapter_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (chapter_id) REFERENCES chapters(chapter_id) ON DELETE SET NULL,
    FOREIGN KEY (lesson_id) REFERENCES lessons(lesson_id) ON DELETE SET NULL
);

-- 10. Bảng ai_feedback (Đo lường độ chính xác và đánh giá phản hồi của AI)
CREATE TABLE IF NOT EXISTS ai_feedback (
    feedback_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    message_id INT NULL,
    question_text TEXT NOT NULL,
    ai_response TEXT NOT NULL,
    rating ENUM('helpful', 'unhelpful') NOT NULL,
    comment TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ai_feedback_user (user_id),
    INDEX idx_ai_feedback_rating (rating),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (message_id) REFERENCES ai_chat_history(message_id) ON DELETE SET NULL
);

USE AI_Learning_Platform;
SHOW TABLES;
