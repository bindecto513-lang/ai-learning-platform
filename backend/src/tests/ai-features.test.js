import test from 'node:test'
import assert from 'node:assert/strict'
import { buildAiContext, submitFeedback } from '../controllers/ai.controller.js'

test('submitFeedback validates required rating and content', async () => {
  let status = null
  let jsonResult = null
  const mockRes = {
    status(code) {
      status = code
      return this
    },
    json(payload) {
      jsonResult = payload
      return this
    },
  }

  // Thiếu rating hợp lệ
  await submitFeedback({ body: { rating: 'invalid' } }, mockRes, () => {})
  assert.equal(status, 400)
  assert.match(jsonResult.message, /helpful hoặc unhelpful/)

  // Thiếu questionText / aiResponse
  status = null
  await submitFeedback({ body: { rating: 'helpful', questionText: '' } }, mockRes, () => {})
  assert.equal(status, 400)
  assert.match(jsonResult.message, /Thiếu nội dung câu hỏi/)
})

test('buildAiContext handles chapter and quiz question context', () => {
  const chapterCtx = buildAiContext({
    chapterTitle: 'Dữ liệu kiểu mảng',
    chapterDescription: 'Khai báo và duyệt mảng một chiều',
  })
  assert.match(chapterCtx, /Dữ liệu kiểu mảng/)
  assert.match(chapterCtx, /Khai báo và duyệt mảng/)

  const quizCtx = buildAiContext({
    questionContent: 'Mảng trong C++ đánh chỉ số từ mấy?',
    questionExplanation: 'Chỉ số bắt đầu từ 0',
  })
  assert.match(quizCtx, /Mảng trong C\+\+/)
  assert.match(quizCtx, /Chỉ số bắt đầu từ 0/)
})
