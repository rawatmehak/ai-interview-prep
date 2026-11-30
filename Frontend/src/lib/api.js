const API_BASE_URL = (import.meta.env.VITE_API_URL || '').trim().replace(/\/+$/, '')
const REQUEST_TIMEOUT_MS = 60_000
const QUESTION_GENERATION_TIMEOUT_MS = 180_000

async function postJson(
  path,
  payload,
  { logRequest = false, timeoutMs = REQUEST_TIMEOUT_MS } = {},
) {
  if (!API_BASE_URL) {
    throw new Error('VITE_API_URL is not configured. Set it to the FastAPI backend URL.')
  }

  const requestUrl = `${API_BASE_URL}${path}`
  if (logRequest) {
    console.info('[interview API] Request URL:', requestUrl)
    console.info('[interview API] Request payload:', payload)
  }

  const controller = new AbortController()
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs)
  let response
  try {
    response = await fetch(requestUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: controller.signal,
    })
  } catch (error) {
    clearTimeout(timeoutId)
    if (logRequest) console.error('[interview API] Request failed:', error)
    if (error instanceof Error && error.name === 'AbortError') {
      throw new Error(`The API request timed out after ${timeoutMs / 1000} seconds.`, {
        cause: error,
      })
    }
    const detail = error instanceof Error ? ` ${error.message}` : ''
    throw new Error(`Could not connect to the API at ${API_BASE_URL}.${detail}`, {
      cause: error,
    })
  }
  if (logRequest) console.info('[interview API] Response status:', response.status)

  let data
  try {
    data = await response.json()
  } catch (error) {
    clearTimeout(timeoutId)
    if (error instanceof Error && error.name === 'AbortError') {
      throw new Error(`The API request timed out after ${timeoutMs / 1000} seconds.`, {
        cause: error,
      })
    }
    throw new Error(`The API returned an invalid response (${response.status}).`, {
      cause: error,
    })
  }
  clearTimeout(timeoutId)

  if (!response.ok) {
    const detail = data?.detail
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg).filter(Boolean).join('; ')
      : typeof detail === 'string'
        ? detail
        : `The API request failed (${response.status} ${response.statusText}).`
    throw new Error(message)
  }

  return data
}

export async function generateQuestions({ interviewType, difficulty, questionCount }) {
  const payload = {
    interview_type: interviewType,
    difficulty,
    number_of_questions: questionCount,
  }
  const response = await postJson('/api/interview/generate', payload, {
    logRequest: true,
    timeoutMs: QUESTION_GENERATION_TIMEOUT_MS,
  })
  const questions = response?.data?.questions ?? response?.questions
  console.info('[interview API] Parsed questions:', questions)

  if (
    !Array.isArray(questions)
    || questions.length === 0
    || !questions.every((item) => typeof item === 'string' && item.trim().length > 0)
  ) {
    throw new Error('The API response did not contain a valid questions list.')
  }

  return questions
}

export async function evaluateAnswer(question, answer) {
  const data = await postJson('/api/interview/evaluate', { question, answer })
  if (
    typeof data?.score !== 'number'
    || !Number.isFinite(data.score)
    || data.score < 0
    || data.score > 10
    || typeof data.feedback !== 'string'
    || !Array.isArray(data.strengths)
    || !data.strengths.every((item) => typeof item === 'string')
    || !Array.isArray(data.improvements)
    || !data.improvements.every((item) => typeof item === 'string')
  ) {
    throw new Error('The API response did not contain a valid evaluation.')
  }

  return {
    score: data.score,
    feedback: data.feedback,
    strengths: data.strengths,
    improvements: data.improvements,
  }
}
