import { Link } from 'react-router-dom'
import Icon from '../components/Icon.jsx'
import PageHeading from '../components/PageHeading.jsx'
import { useInterview } from '../context/useInterview.js'

function formatDate(value) {
  return new Date(value).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

function HistoryPage() {
  const { history } = useInterview()

  return (
    <div className="history-page">
      <PageHeading
        eyebrow="YOUR JOURNEY"
        title="Practice adds up."
        description="Look back at your sessions and notice how far you’ve come."
        action={<Link className="button button-primary" to="/setup"><Icon name="spark" size={17} /> New session</Link>}
      />

      <section className="history-summary-row">
        <article className="history-summary-card">
          <span className="history-summary-icon purple-soft"><Icon name="file" size={18} /></span>
          <div><strong>{history.length}</strong><span>practice sessions</span></div>
        </article>
        <article className="history-summary-card">
          <span className="history-summary-icon green-soft"><Icon name="trophy" size={18} /></span>
          <div><strong>{history.length ? Math.round(history.reduce((total, item) => total + item.score, 0) / history.length) : 0}<small>/10</small></strong><span>average score</span></div>
        </article>
        <article className="history-summary-card">
          <span className="history-summary-icon orange-soft"><Icon name="clock" size={18} /></span>
          <div><strong>{history.reduce((total, item) => total + item.questionsAttempted, 0)}</strong><span>questions practiced</span></div>
        </article>
      </section>

      <section className="history-table-card">
        <div className="history-table-heading">
          <div><h2>Previous sessions</h2><p>Your practice history, all in one place.</p></div>
          <span className="session-count">{history.length} sessions</span>
        </div>
        {history.length ? (
          <div className="history-table-wrap">
            <table className="history-table">
              <thead>
                <tr><th>INTERVIEW TYPE</th><th>DIFFICULTY</th><th>DATE</th><th>QUESTIONS</th><th>SCORE</th></tr>
              </thead>
              <tbody>
                {history.map((item) => (
                  <tr key={item.id}>
                    <td><span className="history-type-icon"><Icon name={item.interviewType === 'AI/ML' ? 'brain' : item.interviewType === 'HR' ? 'people' : 'code'} size={17} /></span><strong>{item.interviewType}</strong></td>
                    <td><span className={`difficulty-tag difficulty-${item.difficulty.toLowerCase()}`}>{item.difficulty}</span></td>
                    <td>{formatDate(item.date)}</td>
                    <td>{item.questionsAttempted}</td>
                    <td><span className="history-score">{item.score}<small>/10</small></span></td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div className="history-mobile-list">
              {history.map((item) => (
                <article className="history-mobile-card" key={item.id}>
                  <div className="history-mobile-top">
                    <span className="history-type-icon"><Icon name={item.interviewType === 'AI/ML' ? 'brain' : item.interviewType === 'HR' ? 'people' : 'code'} size={17} /></span>
                    <strong>{item.interviewType}</strong>
                    <span className="history-score">{item.score}<small>/10</small></span>
                  </div>
                  <div className="history-mobile-meta"><span>{item.difficulty}</span><span>{item.questionsAttempted} {item.questionsAttempted === 1 ? 'question' : 'questions'}</span><span>{formatDate(item.date)}</span></div>
                </article>
              ))}
            </div>
          </div>
        ) : (
          <div className="history-empty">
            <span><Icon name="clock" size={25} /></span>
            <h3>Your next chapter starts here.</h3>
            <p>Complete a practice session and your history will show up here.</p>
            <Link className="button button-primary" to="/setup">Start your first interview <Icon name="arrow" size={17} /></Link>
          </div>
        )}
      </section>
    </div>
  )
}

export default HistoryPage
