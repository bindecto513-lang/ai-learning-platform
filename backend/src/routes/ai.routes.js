import { Router } from 'express'
import { ask, getChatHistory, submitFeedback } from '../controllers/ai.controller.js'
import { requireAuth } from '../middleware/auth.js'

const router = Router()

router.post('/ask', requireAuth, ask)
router.get('/history', requireAuth, getChatHistory)
router.post('/feedback', requireAuth, submitFeedback)

export default router
