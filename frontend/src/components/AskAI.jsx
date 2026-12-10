import { useState } from 'react'
import { Link } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import api from '../api/client.js'

// Khung hỏi AI nhanh. Truyền chapterId, lessonId hoặc questionId để AI có ngữ cảnh.
export default function AskAI({ chapterId, lessonId, questionId }) {
  const [question, setQuestion] = useState('')
  const [askedQuestion, setAskedQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [messageId, setMessageId] = useState(null)
  const [rating, setRating] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleAsk = async (e) => {
    e.preventDefault()
    const trimmed = question.trim()
    if (!trimmed) return
    setLoading(true)
    setError('')
    setAnswer('')
    setMessageId(null)
    setRating('')
    setAskedQuestion(trimmed)
    try {
      const { data } = await api.post('/ai/ask', {
        question: trimmed,
        chapterId,
        lessonId,
        questionId,
      })
      setAnswer(data.answer)
      setMessageId(data.bot_message_id || null)
    } catch (err) {
      setError(err.response?.data?.message || 'Không hỏi được AI, thử lại sau')
    } finally {
      setLoading(false)
    }
  }

  const handleFeedback = async (value) => {
    if (rating || !answer) return
    try {
      await api.post('/ai/feedback', {
        messageId,
        questionText: askedQuestion,
        aiResponse: answer,
        rating: value,
      })
      setRating(value)
    } catch {
      // Bỏ qua lỗi feedback để không gián đoạn
    }
  }

  return (
    <section className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
        <h3 style={{ margin: 0 }}>Hỏi AI Tutor</h3>
        <Link to="/ai-tutor" style={{ fontSize: 13, fontWeight: 600, color: '#4f46e5', textDecoration: 'none' }}>
          Mở toàn màn hình →
        </Link>
      </div>
      <form onSubmit={handleAsk} className="row">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Nhập câu hỏi về bài học..."
          aria-label="Nhập câu hỏi cho AI Tutor"
        />
        <button disabled={loading}>{loading ? 'Đang trả lời...' : 'Gửi'}</button>
      </form>
      {error && <p className="error">{error}</p>}
      {answer && (
        <div className="ai-answer">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{answer}</ReactMarkdown>
          <div style={{ display: 'flex', gap: 8, marginTop: 10, alignItems: 'center', fontSize: 12, color: '#64748b' }}>
            <span>Đánh giá:</span>
            <button
              type="button"
              onClick={() => handleFeedback('helpful')}
              disabled={Boolean(rating)}
              style={{ padding: '2px 8px', fontSize: 12, cursor: rating ? 'default' : 'pointer' }}
            >
              👍 {rating === 'helpful' ? 'Đã thích' : 'Hữu ích'}
            </button>
            <button
              type="button"
              onClick={() => handleFeedback('unhelpful')}
              disabled={Boolean(rating)}
              style={{ padding: '2px 8px', fontSize: 12, cursor: rating ? 'default' : 'pointer' }}
            >
              👎 {rating === 'unhelpful' ? 'Đã báo lỗi' : 'Chưa đúng'}
            </button>
          </div>
        </div>
      )}
    </section>
  )
}
