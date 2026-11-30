import { Link, Navigate } from 'react-router-dom'
import Icon from '../components/Icon.jsx'
import PageHeading from '../components/PageHeading.jsx'
import { useInterview } from '../context/useInterview.js'

function ResultsPage() {
  const { summary } = useInterview()

  if (!summary) return <Navigate to="/" replace />

  return (
    <div className="results-page">
      <PageHeading
        eyebrow="SESSION COMPLETE"
        title="Look how far you came."
        description="Every practice session is progress. Here’s a snapshot of this one."
      />

      <section className="results-hero">
        <div className="results-score">
          <span className="results-score-icon"><Icon name="trophy" size={20} /></span>
          <span className="results-overline">OVERALL SCORE</span>
          <div><strong>{summary.score}</strong><span>/10</span></div>
          <p>{summary.score >= 8 ? 'Excellent momentum' : summary.score >= 5 ? 'A solid foundation' : 'A great place to grow'}</p>
        </div>
        <div className="results-hero-copy">
          <span className="result-chip">{summary.interviewType} · {summary.difficulty}</span>
          <h2>Your next interview is already looking brighter.</h2>
          <p>{summary.summary}</p>
          <div className="results-quick-stats">
            <div><strong>{summary.attempted}</strong><span>questions attempted</span></div>
            <div><strong>{summary.totalQuestions}</strong><span>in this session</span></div>
          </div>
        </div>
        <div className="results-decoration" aria-hidden="true"><span>✦</span><span>✳</span><span>✧</span></div>
      </section>

      <section className="suggestions-card">
        <div className="suggestion-heading">
          <span className="suggestion-icon"><Icon name="spark" size={18} /></span>
          <div><h2>Your next steps</h2><p>A few ideas to carry into your next practice.</p></div>
        </div>
        {summary.improvementSuggestions.length > 0 ? (
          <ul className="suggestion-list">
            {summary.improvementSuggestions.map((suggestion, index) => (
              <li key={suggestion}><span>{String(index + 1).padStart(2, '0')}</span>{suggestion}</li>
            ))}
          </ul>
        ) : (
          <p className="empty-suggestions">Answer a few questions next time to get personalized suggestions here.</p>
        )}
      </section>

      <div className="results-actions">
        <Link className="button button-primary" to="/setup">Start another interview <Icon name="arrow" size={17} /></Link>
        <Link className="button button-secondary" to="/history">View interview history</Link>
      </div>
    </div>
  )
}

export default ResultsPage
