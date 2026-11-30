import { useState } from 'react'
import { evaluateAnswer as evaluateAnswerRequest, generateQuestions } from '../lib/api.js'
import { INITIAL_HISTORY } from '../data/mockData.js'
import { InterviewContext } from './InterviewContext.jsx'

const DEFAULT_SETUP = {
  interviewType: 'Technical',
  difficulty: 'Medium',
  questionCount: 5,
}

function InterviewProvider({ children }) {
  const [setup, setSetup] = useState(DEFAULT_SETUP)
  const [questionIndex, setQuestionIndex] = useState(0)
  const [questions, setQuestions] = useState([])
  const [answers, setAnswers] = useState({})
  const [evaluations, setEvaluations] = useState({})
  const [currentFeedback, setCurrentFeedback] = useState(null)
  const [summary, setSummary] = useState(null)
  const [history, setHistory] = useState(INITIAL_HISTORY)
  const [isGenerating, setIsGenerating] = useState(false)
  const [generationError, setGenerationError] = useState('')
  const [isEvaluating, setIsEvaluating] = useState(false)
  const [evaluationError, setEvaluationError] = useState('')

  async function startInterview(nextSetup) {
    setIsGenerating(true)
    setGenerationError('')
    try {
      const generatedQuestions = await generateQuestions(nextSetup)
      setSetup(nextSetup)
      setQuestions(generatedQuestions)
      setQuestionIndex(0)
      setAnswers({})
      setEvaluations({})
      setCurrentFeedback(null)
      setSummary(null)
      setEvaluationError('')
      return true
    } catch (error) {
      setGenerationError(
        error instanceof Error ? error.message : 'Unable to generate interview questions.',
      )
      return false
    } finally {
      setIsGenerating(false)
    }
  }

  async function submitAnswer(answer) {
    const cleanAnswer = answer.trim()
    if (!cleanAnswer) return false
    const question = questions[questionIndex]
    if (!question) {
      setEvaluationError('There is no active question to evaluate. Start a new interview.')
      return false
    }

    setIsEvaluating(true)
    setEvaluationError('')
    try {
      const evaluation = await evaluateAnswerRequest(question, cleanAnswer)
      setAnswers((previous) => ({ ...previous, [questionIndex]: cleanAnswer }))
      setEvaluations((previous) => ({ ...previous, [questionIndex]: evaluation }))
      setCurrentFeedback({
        ...evaluation,
        question,
        answer: cleanAnswer,
        questionNumber: questionIndex + 1,
      })
      return true
    } catch (error) {
      setEvaluationError(
        error instanceof Error ? error.message : 'Unable to evaluate this answer.',
      )
      return false
    } finally {
      setIsEvaluating(false)
    }
  }

  function updateAnswerDraft(index, answer) {
    setAnswers((previous) => ({ ...previous, [index]: answer }))
  }

  function finishInterview() {
    const completed = Object.values(evaluations)
    const score = completed.length
      ? Math.round(completed.reduce((total, item) => total + item.score, 0) / completed.length)
      : 0
    const improvementSuggestions = [
      ...new Set(completed.flatMap((item) => item.improvements)),
    ].slice(0, 4)
    const result = {
      score,
      attempted: completed.length,
      totalQuestions: questions.length,
      interviewType: setup.interviewType,
      difficulty: setup.difficulty,
      improvementSuggestions,
      summary:
        score >= 8
          ? 'You showed strong preparation. Keep practicing concise, evidence-backed answers.'
          : score >= 5
            ? 'You have a good foundation. Add concrete examples and explain your reasoning.'
            : 'A little more practice will help. Focus on clear structure and specific examples.',
    }

    setSummary(result)
    setHistory((previous) => [
      {
        id: `session-${Date.now()}`,
        interviewType: setup.interviewType,
        difficulty: setup.difficulty,
        score,
        questionsAttempted: completed.length,
        date: new Date().toISOString(),
      },
      ...previous,
    ])
  }

  function advanceQuestion() {
    setCurrentFeedback(null)
    if (questionIndex >= questions.length - 1) {
      finishInterview()
      return 'results'
    }
    setQuestionIndex((index) => index + 1)
    return 'practice'
  }

  const value = {
    setup,
    setSetup,
    questionIndex,
    questions,
    answers,
    currentFeedback,
    summary,
    history,
    isGenerating,
    generationError,
    isEvaluating,
    evaluationError,
    startInterview,
    submitAnswer,
    updateAnswerDraft,
    advanceQuestion,
  }

  return (
    <InterviewContext.Provider value={value}>
      {children}
    </InterviewContext.Provider>
  )
}

export default InterviewProvider
