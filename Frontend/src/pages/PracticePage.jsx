import { Navigate, useNavigate } from 'react-router-dom'
import Icon from '../components/Icon.jsx'
import PageHeading from '../components/PageHeading.jsx'
import { useInterview } from '../context/useInterview.js'

function PracticePage() {
  const navigate = useNavigate()
  const {
    setup,
    questionIndex,
    questions,
    answers,
    updateAnswerDraft,
    submitAnswer,
    advanceQuestion,
    isEvaluating,
    evaluationError,
  } = useInterview()
  const draft = answers[questionIndex] ?? ''
  const question = questions[questionIndex]
  const isLastQuestion = questionIndex === questions.length - 1
  const wordCount = draft.trim() ? draft.trim().split(/\s+/).length : 0
  const progress = ((questionIndex + 1) / questions.length) * 100

  if (!question) return <Navigate to="/setup" replace />

  async function handleSubmit(event) {
    event.preventDefault()
    if (await submitAnswer(draft)) navigate('/feedback')
  }

  function handleNext() {
    const destination = advanceQuestion()
    navigate(destination === 'results' ? '/results' : '/practice')
  }

  return (
    <div className="practice-page">
      <PageHeading
        eyebrow={`${setup.interviewType.toUpperCase()} PRACTICE`}
        title="Take a moment. You’ve got this."
        description="There’s no timer and no pressure. Give your answer the space it needs."
        action={<span className="difficulty-pill">{setup.difficulty} level</span>}
      />

      <div className="practice-layout">
        <aside className="practice-aside">
          <div className="session-card">
            <div className="session-card-top">
              <span className="session-card-icon"><Icon name="file" size={18} /></span>
              <span>YOUR SESSION</span>
            </div>
            <strong>{setup.interviewType}</strong>
            <div className="session-meta">
              <span>{setup.difficulty}</span><i /> <span>{questions.length} questions</span>
            </div>
            <div className="session-progress-copy">
              <span>Session progress</span>
              <strong>{questionIndex + 1} <small>/ {questions.length}</small></strong>
            </div>
            <div className="progress-track"><span style={{ width: `${progress}%` }} /></div>
            <p className="progress-hint">{Math.round(progress)}% complete</p>
          </div>
          <div className="encouragement-card">
            <span className="encouragement-spark"><Icon name="spark" size={18} /></span>
            <h3>A little reminder</h3>
            <p>It’s okay to pause and think. Clear answers come from taking your time.</p>
          </div>
        </aside>

        <section className="question-card">
          <div className="question-card-header">
            <div><span className="question-label">QUESTION {String(questionIndex + 1).padStart(2, '0')}</span><span className="question-category">{setup.interviewType} · {setup.difficulty}</span></div>
            <span className="question-count-badge">{questionIndex + 1} of {questions.length}</span>
          </div>
          <h2 className="interview-question">{question}</h2>
          <div className="answer-prompt"><span className="prompt-line" />Your answer</div>
          <form onSubmit={handleSubmit} aria-busy={isEvaluating}>
            <label className="sr-only" htmlFor="answer">Write your answer</label>
            <textarea
              id="answer"
              className="answer-textarea"
              value={draft}
              onChange={(event) => updateAnswerDraft(questionIndex, event.target.value)}
              placeholder="Start wherever feels natural. You can organize your thoughts as you go..."
              rows={8}
            />
            <div className="answer-meta">
              <span><Icon name="spark" size={14} /> Tip: specific examples make answers memorable.</span>
              <span>{wordCount} words</span>
            </div>
            {evaluationError && (
              <div className="api-error" role="alert">
                <strong>Couldn’t evaluate this answer</strong>
                <span>{evaluationError}</span>
              </div>
            )}
            <div className="practice-actions">
              <button className="button button-primary" type="submit" disabled={!draft.trim() || isEvaluating}>
                {isEvaluating ? 'Evaluating answer…' : 'Submit answer'}
                {!isEvaluating && <Icon name="arrow" size={17} />}
              </button>
              <button className="button button-quiet" type="button" onClick={handleNext} disabled={isEvaluating}>
                {isLastQuestion ? 'View results' : 'Next question'}
                <Icon name="chevron" size={16} />
              </button>
            </div>
          </form>
        </section>
      </div>
    </div>
  )
}

export default PracticePage
