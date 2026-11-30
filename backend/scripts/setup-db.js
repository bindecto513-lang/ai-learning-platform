// Chạy schema.sql và seed.sql bằng Node.js (không cần lệnh `mysql` trong PATH).
// Dùng thông tin DB_HOST / DB_USER / DB_PASSWORD trong backend/.env
import 'dotenv/config'
import fs from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import mysql from 'mysql2/promise'
import { seedLessons } from '../src/utils/seed-lessons.js'
import { seedQuizzes } from '../src/utils/seed-quizzes.js'

const dir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../database')
const files = ['schema.sql', 'seed.sql']

let conn
try {
  // Chưa chọn database vì schema.sql sẽ tự tạo
  conn = await mysql.createConnection({
    host: process.env.DB_HOST,
    user: process.env.DB_USER,
    password: process.env.DB_PASSWORD,
    port: process.env.DB_PORT ? Number(process.env.DB_PORT) : 3306,
    charset: 'utf8mb4',
    multipleStatements: true,
  })

  for (const file of files) {
    const sql = await fs.readFile(path.join(dir, file), 'utf8')
    await conn.query(sql)
    console.log(`Đã chạy ${file}`)
  }

  // Chạy migration nâng cấp các bảng đã tồn tại (nếu có)
  const migrations = [
    'ALTER TABLE users ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP',
    'ALTER TABLE chapters ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP',
    'ALTER TABLE lessons ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP',
    'ALTER TABLE lessons ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP',
    'ALTER TABLE lessons ADD INDEX IF NOT EXISTS idx_lessons_chapter_order (chapter_id, order_index)',
    'ALTER TABLE lesson_progress ADD INDEX IF NOT EXISTS idx_lesson_progress_lookup (user_id, status)',
    'ALTER TABLE lesson_questions ADD INDEX IF NOT EXISTS idx_lesson_questions_lookup (lesson_id, chapter_id)',
    'ALTER TABLE questions ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP',
    'ALTER TABLE questions ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP',
    'ALTER TABLE questions ADD INDEX IF NOT EXISTS idx_questions_chapter (chapter_id)',
    'ALTER TABLE quiz_results ADD COLUMN IF NOT EXISTS answers_detail JSON NULL',
    'ALTER TABLE quiz_results ADD INDEX IF NOT EXISTS idx_quiz_results_user_chapter (user_id, chapter_id, completed_at)',
    'ALTER TABLE progress ADD INDEX IF NOT EXISTS idx_progress_user_status (user_id, status)',
  ]
  for (const statement of migrations) {
    try {
      await conn.query(statement)
    } catch (migErr) {
      console.warn(`Lưu ý migration: ${migErr.message}`)
    }
  }

  const { lessonCount, questionCount } = await seedLessons(conn, dir)
  console.log(`Đã nạp ${lessonCount} bài học và ${questionCount} câu hỏi từ các file bài học.`)
  const { questionCount: quizQuestionCount } = await seedQuizzes(conn, dir)
  console.log(`Đã nạp ${quizQuestionCount} câu hỏi Quiz từ các file quiz_*.md.`)
  console.log('Tạo database và cập nhật tối ưu hoàn tất.')
} catch (err) {
  console.error('Lỗi khi tạo database:', err.message)
  console.error('Kiểm tra lại DB_HOST, DB_USER, DB_PASSWORD trong backend/.env và MySQL đã chạy chưa.')
  process.exitCode = 1
} finally {
  await conn?.end()
}
