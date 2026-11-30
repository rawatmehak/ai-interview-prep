import { Navigate, useNavigate } from 'react-router-dom'
import Icon from '../components/Icon.jsx'
import PageHeading from '../components/PageHeading.jsx'
import { useInterview } from '../context/useInterview.js'

const GEMINI_FALLBACK_FEEDBACK =
  'Gemini was unavailable, so this preliminary score is based on answer length and visible explanatory or example language, not verified accuracy.'

function FeedbackPage() {
  const navigate = useNavigate()
  const { currentFeedback, questionIndex, questions, advanceQuestion } = useInterview()

  if (!currentFeedback) return <Navigate to="/practice" replace />

  const isLastQuestion = questionIndex === questions.length - 1
  const scoreAngle = `${currentFeedback.score * 36}deg`
  const feedback = currentFeedback.feedback === GEMINI_FALLBACK_FEEDBACK
    ? null
    : currentFeedback.feedback

  function continueSession() {
    const destination = advanceQuestion()
    navigate(destination === 'results' ? '/results' : '/practice')
  }

  return (
    <div className="feedback-page">
      <PageHeading
        eyebrow={`QUESTION ${String(currentFeedback.questionNumber).padStart(2, '0')} FEEDBACK`}
        title="You showed up. That counts."
        description="Take the useful bits with you and keep building."
      />

      <section className="feedback-overview">
        <div className="score-ring" style={{ '--score-angle': scoreAngle }}>
          <div className="score-ring-inner">
            <span>YOUR SCORE</span>
            <strong>{currentFeedback.score}<small>/10</small></strong>
          </div>
        </div>
        <div className="feedback-summary">
          <span className="feedback-summary-label"><Icon name="spark" size={16} /> ANSWER REVIEW</span>
          <h2>A thoughtful effort.</h2>
          {feedback && <p>{feedback}</p>}
          <div className="reviewed-question">
            <span>QUESTION</span>
            <strong>{currentFeedback.question}</strong>
          </div>
        </div>
      </section>

      <div className="feedback-columns">
        <section className="feedback-list-card strengths-card">
          <div className="feedback-list-heading">
            <span className="list-heading-icon"><Icon name="check" size={17} /></span>
            <div><h2>What went well</h2><p>Keep doing more of this.</p></div>
          </div>
          <ul>
            {currentFeedback.strengths.map((strength) => (
              <li key={strength}><span className="list-check"><Icon name="check" size={13} /></span>{strength}</li>
            ))}
          </ul>
        </section>
        <section className="feedback-list-card improvement-card">
          <div className="feedback-list-heading">
            <span className="list-heading-icon"><Icon name="spark" size={17} /></span>
            <div><h2>Room to grow</h2><p>Small changes, stronger answers.</p></div>
          </div>
          <ul>
            {currentFeedback.improvements.map((improvement) => (
              <li key={improvement}><span className="list-bullet" />{improvement}</li>
            ))}
          </ul>
        </section>
      </div>

      <div className="feedback-footer">
        <span><Icon name="file" size={16} /> Your answer has been saved to this session.</span>
        <button className="button button-primary" onClick={continueSession} type="button">
          {isLastQuestion ? 'See your results' : 'Continue'}
          <Icon name="arrow" size={17} />
        </button>
      </div>
    </div>
  )
}

export default FeedbackPage
