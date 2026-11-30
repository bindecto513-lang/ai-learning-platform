import { pool } from '../config/db.js'
import { askLLM } from '../services/llm.service.js'

export function buildAiContext({ chapterTitle, chapterDescription, questionContent, questionExplanation } = {}) {
  if (questionContent) {
    const lines = [`Câu quiz: ${questionContent}`]
    if (questionExplanation) lines.push(`Giải thích: ${questionExplanation}`)
    return lines.join('\n')
  }

  if (chapterTitle) {
    return `Chương đang học: ${chapterTitle}${chapterDescription ? `. ${chapterDescription}` : ''}`
  }

  return ''
}

// Hỏi AI. Có thể gắn kèm questionId (đang làm câu nào) hoặc chapterId/lessonId (đang học bài nào)
export async function ask(req, res, next) {
  try {
    const { question, chapterId, lessonId, questionId } = req.body
    if (!question || !question.trim()) {
      return res.status(400).json({ message: 'Vui lòng nhập câu hỏi' })
    }

    let context = ''
    if (questionId) {
      const [rows] = await pool.execute(
        'SELECT content, explanation FROM questions WHERE question_id = ?',
        [questionId],
      )
      if (rows[0]) {
        context = buildAiContext({
          questionContent: rows[0].content,
          questionExplanation: rows[0].explanation ?? '',
        })
      }
    } else if (chapterId) {
      const [rows] = await pool.execute(
        'SELECT title, description FROM chapters WHERE chapter_id = ?',
        [chapterId],
      )
      if (rows[0]) {
        context = buildAiContext({
          chapterTitle: rows[0].title,
          chapterDescription: rows[0].description ?? '',
        })
      }
    }

    const trimmedQuestion = question.trim().slice(0, 1000)
    const answer = await askLLM({ question: trimmedQuestion, context })

    let userMessageId = null
    let botMessageId = null

    // Lưu vào lịch sử hội thoại nếu có thông tin user
    if (req.user?.id) {
      const [userMsg] = await pool.execute(
        `INSERT INTO ai_chat_history (user_id, chapter_id, lesson_id, role, content)
         VALUES (?, ?, ?, 'user', ?)`,
        [req.user.id, chapterId || null, lessonId || null, trimmedQuestion],
      )
      userMessageId = userMsg.insertId

      const [botMsg] = await pool.execute(
        `INSERT INTO ai_chat_history (user_id, chapter_id, lesson_id, role, content)
         VALUES (?, ?, ?, 'assistant', ?)`,
        [req.user.id, chapterId || null, lessonId || null, answer],
      )
      botMessageId = botMsg.insertId
    }

    res.json({
      answer,
      user_message_id: userMessageId,
      bot_message_id: botMessageId,
    })
  } catch (err) {
    next(err)
  }
}

// Lấy lịch sử chat của học viên
export async function getChatHistory(req, res, next) {
  try {
    const { chapterId, lessonId } = req.query
    let query = 'SELECT message_id, user_id, chapter_id, lesson_id, role, content, created_at FROM ai_chat_history WHERE user_id = ?'
    const params = [req.user.id]

    if (lessonId) {
      query += ' AND lesson_id = ?'
      params.push(lessonId)
    } else if (chapterId) {
      query += ' AND chapter_id = ?'
      params.push(chapterId)
    }

    query += ' ORDER BY created_at ASC LIMIT 50'
    const [rows] = await pool.execute(query, params)
    res.json(rows)
  } catch (err) {
    next(err)
  }
}

// Gửi đánh giá phản hồi của AI (phục vụ đo lường độ chính xác đồ án)
export async function submitFeedback(req, res, next) {
  try {
    const { messageId, questionText, aiResponse, rating, comment } = req.body
    if (!['helpful', 'unhelpful'].includes(rating)) {
      return res.status(400).json({ message: 'Đánh giá phải là helpful hoặc unhelpful' })
    }
    if (!questionText || !aiResponse) {
      return res.status(400).json({ message: 'Thiếu nội dung câu hỏi hoặc câu trả lời' })
    }

    const [result] = await pool.execute(
      `INSERT INTO ai_feedback (user_id, message_id, question_text, ai_response, rating, comment)
       VALUES (?, ?, ?, ?, ?, ?)`,
      [req.user.id, messageId || null, questionText, aiResponse, rating, comment || null],
    )

    res.json({ success: true, feedback_id: result.insertId })
  } catch (err) {
    next(err)
  }
}
