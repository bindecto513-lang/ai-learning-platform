import { useEffect, useRef, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import api from '../api/client.js'
import AppShell from '../components/AppShell.jsx'
import Icon from '../components/HomeIcons.jsx'
import { cleanTitle, toList } from '../utils/chapters.js'
import '../styles/ai-tutor.css'

const QUICK_PROMPTS = [
  'Giải thích sự khác nhau giữa biến tham chiếu (&) và con trỏ (*) trong C++?',
  'Khi nào nên dùng vòng lặp for, while và do-while?',
  'Mảng 1 chiều trong C++ khai báo và duyệt phần tử như thế nào?',
  'Cho ví dụ minh họa cấu trúc struct trong C++ dễ hiểu.',
]

export default function AiTutor() {
  const [chapters, setChapters] = useState([])
  const [selectedChapterId, setSelectedChapterId] = useState('')
  const [messages, setMessages] = useState([])
  const [loadingHistory, setLoadingHistory] = useState(true)
  const [question, setQuestion] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')
  const [ratings, setRatings] = useState({})
  const endRef = useRef(null)

  useEffect(() => {
    api.get('/chapters')
      .then((res) => setChapters(toList(res, 'chapters')))
      .catch(() => {})
  }, [])

  useEffect(() => {
    let ignore = false
    setLoadingHistory(true)
    const params = selectedChapterId ? { chapterId: selectedChapterId } : {}
    api.get('/ai/history', { params })
      .then((res) => {
        if (!ignore) {
          setMessages(Array.isArray(res.data) ? res.data : [])
        }
      })
      .catch(() => {
        if (!ignore) setMessages([])
      })
      .finally(() => {
        if (!ignore) setLoadingHistory(false)
      })
    return () => {
      ignore = true
    }
  }, [selectedChapterId])

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, sending])

  const sendQuestion = async (textToSend) => {
    const trimmed = textToSend.trim()
    if (!trimmed || sending) return

    setError('')
    setSending(true)
    setQuestion('')

    const tempUserId = `temp-u-${Date.now()}`
    setMessages((prev) => [
      ...prev,
      { message_id: tempUserId, role: 'user', content: trimmed },
    ])

    try {
      const { data } = await api.post('/ai/ask', {
        question: trimmed,
        chapterId: selectedChapterId ? Number(selectedChapterId) : undefined,
      })

      setMessages((prev) => [
        ...prev.filter((m) => m.message_id !== tempUserId),
        { message_id: data.user_message_id || tempUserId, role: 'user', content: trimmed },
        {
          message_id: data.bot_message_id || `temp-a-${Date.now()}`,
          role: 'assistant',
          content: data.answer,
          questionText: trimmed,
        },
      ])
    } catch (err) {
      setError(err.response?.data?.message || 'Không kết nối được với AI Tutor, vui lòng thử lại.')
    } finally {
      setSending(false)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    sendQuestion(question)
  }

  const handleFeedback = async (msg, index, rating) => {
    const key = msg.message_id || index
    if (ratings[key]) return

    const prevMsg = index > 0 ? messages[index - 1] : null
    const qText = msg.questionText || (prevMsg?.role === 'user' ? prevMsg.content : 'Câu hỏi C++')

    try {
      await api.post('/ai/feedback', {
        messageId: typeof msg.message_id === 'number' ? msg.message_id : null,
        questionText: qText,
        aiResponse: msg.content,
        rating,
      })
      setRatings((prev) => ({ ...prev, [key]: rating }))
    } catch {
      // Bỏ qua lỗi feedback để không gián đoạn trải nghiệm
    }
  }

  const activeChapter = chapters.find((c) => String(c.chapter_id) === String(selectedChapterId))

  return (
    <AppShell
      activeKey="ai"
      title="AI Tutor"
      subtitle="Trợ lý giải đáp lập trình C++ tích hợp trí tuệ nhân tạo"
    >
      <div className="ai-page">
        <aside className="ai-sidebar-card">
          <div className="ai-sidebar-section">
            <h3>Ngữ cảnh chương học</h3>
            <select
              className="ai-select"
              aria-label="Chọn chương học để hỏi AI"
              value={selectedChapterId}
              onChange={(e) => setSelectedChapterId(e.target.value)}
            >
              <option value="">Tất cả chủ đề C++</option>
              {chapters.map((ch) => (
                <option key={ch.chapter_id} value={ch.chapter_id}>
                  Chương {ch.order_index}: {cleanTitle(ch.title)}
                </option>
              ))}
            </select>
          </div>

          <div className="ai-sidebar-section">
            <h3>Câu hỏi gợi ý</h3>
            <div className="ai-prompts">
              {QUICK_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  className="ai-prompt-btn"
                  disabled={sending}
                  onClick={() => sendQuestion(prompt)}
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>

          <div className="ai-tip">
            <strong>Lưu trữ thông minh:</strong> Mọi câu hỏi và câu trả lời của bạn đều được lưu vào cơ sở dữ liệu theo tài khoản để xem lại bất kỳ lúc nào.
          </div>
        </aside>

        <section className="ai-chat-card" aria-label="Khung trò chuyện AI Tutor">
          <header className="ai-chat-header">
            <div className="ai-chat-title">
              <div className="ai-avatar">
                <Icon name="sparkles" size={18} />
              </div>
              <div>
                <h2>Trợ giảng C++ AI</h2>
                <p>Hỗ trợ giải thích khái niệm, đọc hiểu mã nguồn và sửa lỗi C++</p>
              </div>
            </div>
            <span className="ai-context-badge">
              {activeChapter ? `Chương ${activeChapter.order_index}` : 'C++ Tổng quát'}
            </span>
          </header>

          <div className="ai-messages">
            {loadingHistory ? (
              <div className="ai-empty">
                <p>Đang tải lịch sử trò chuyện...</p>
              </div>
            ) : messages.length === 0 ? (
              <div className="ai-empty">
                <Icon name="sparkles" size={32} />
                <h3>Xin chào! Tôi là AI Tutor</h3>
                <p>
                  Hãy nhập câu hỏi bên dưới hoặc chọn một chủ đề gợi ý ở cột bên trái để bắt đầu học C++ cùng AI.
                </p>
              </div>
            ) : (
              messages.map((msg, idx) => {
                const key = msg.message_id || idx
                const rated = ratings[key]
                return (
                  <div
                    key={key}
                    className={`ai-msg ai-msg--${msg.role === 'user' ? 'user' : 'assistant'}`}
                  >
                    <div className="ai-bubble">
                      {msg.role === 'user' ? (
                        msg.content
                      ) : (
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
                      )}
                    </div>
                    {msg.role !== 'user' && (
                      <div className="ai-feedback-bar">
                        <span>Câu trả lời này có hữu ích?</span>
                        <button
                          type="button"
                          className={`ai-fb-btn${rated === 'helpful' ? ' is-selected' : ''}`}
                          disabled={Boolean(rated)}
                          onClick={() => handleFeedback(msg, idx, 'helpful')}
                        >
                          👍 Hữu ích
                        </button>
                        <button
                          type="button"
                          className={`ai-fb-btn${rated === 'unhelpful' ? ' is-selected' : ''}`}
                          disabled={Boolean(rated)}
                          onClick={() => handleFeedback(msg, idx, 'unhelpful')}
                        >
                          👎 Chưa đúng
                        </button>
                      </div>
                    )}
                  </div>
                )
              })
            )}

            {sending && (
              <div className="ai-msg ai-msg--assistant">
                <div className="ai-bubble">AI Tutor đang suy nghĩ và soạn câu trả lời...</div>
              </div>
            )}
            <div ref={endRef} />
          </div>

          <div className="ai-input-area">
            {error && <div className="ai-error-banner">{error}</div>}
            <form className="ai-form" onSubmit={handleSubmit}>
              <input
                type="text"
                className="ai-input"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Nhập thắc mắc về C++ hoặc dán đoạn code cần giải thích..."
                aria-label="Nhập câu hỏi cho AI Tutor"
                disabled={sending}
              />
              <button
                type="submit"
                className="ai-send-btn"
                disabled={sending || !question.trim()}
              >
                <span>{sending ? 'Đang gửi...' : 'Gửi'}</span>
                <Icon name="arrow-right" size={16} />
              </button>
            </form>
          </div>
        </section>
      </div>
    </AppShell>
  )
}
