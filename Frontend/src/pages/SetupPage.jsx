import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Icon from '../components/Icon.jsx'
import PageHeading from '../components/PageHeading.jsx'
import { useInterview } from '../context/useInterview.js'

const interviewTypes = [
  { name: 'Technical', icon: 'code', description: 'Coding, systems & software fundamentals' },
  { name: 'HR', icon: 'people', description: 'Behavioral questions & communication' },
  { name: 'AI/ML', icon: 'brain', description: 'Machine learning & AI concepts' },
]
const difficulties = ['Easy', 'Medium', 'Hard']
const questionCounts = [5, 10, 15]

function SetupPage() {
  const navigate = useNavigate()
  const { setup, startInterview, isGenerating, generationError } = useInterview()
  const [selection, setSelection] = useState(setup)

  async function beginSession(event) {
    event.preventDefault()
    if (await startInterview(selection)) navigate('/practice')
  }

  return (
    <div className="setup-page">
      <PageHeading
        eyebrow="MAKE IT YOURS"
        title="Set up your interview"
        description="Choose a focus and difficulty. We’ll take it one question at a time."
      />

      <form className="setup-card" onSubmit={beginSession} aria-busy={isGenerating}>
        <section className="setup-section">
          <div className="section-title-row">
            <span className="section-step">01</span>
            <div><h2>Choose your interview type</h2><p>What would you like to practice today?</p></div>
          </div>
          <div className="type-grid">
            {interviewTypes.map((type) => (
              <button
                className={`type-card${selection.interviewType === type.name ? ' selected' : ''}`}
                key={type.name}
                onClick={() => setSelection((current) => ({ ...current, interviewType: type.name }))}
                type="button"
                aria-pressed={selection.interviewType === type.name}
              >
                <span className="type-icon"><Icon name={type.icon} size={22} /></span>
                <strong>{type.name}</strong>
                <small>{type.description}</small>
                {selection.interviewType === type.name && <span className="selection-check"><Icon name="check" size={13} /></span>}
              </button>
            ))}
          </div>
        </section>

        <section className="setup-section setup-section-divider">
          <div className="section-title-row">
            <span className="section-step">02</span>
            <div><h2>Set your difficulty</h2><p>Pick the pace that feels right for you.</p></div>
          </div>
          <div className="difficulty-row">
            {difficulties.map((difficulty, index) => (
              <button
                className={`difficulty-option${selection.difficulty === difficulty ? ' selected' : ''}`}
                key={difficulty}
                onClick={() => setSelection((current) => ({ ...current, difficulty }))}
                type="button"
                aria-pressed={selection.difficulty === difficulty}
              >
                <span className={`difficulty-dots dots-${index + 1}`}><i /><i /><i /></span>
                <span><strong>{difficulty}</strong><small>{['Build the basics', 'A balanced challenge', 'Push your thinking'][index]}</small></span>
                {selection.difficulty === difficulty && <Icon name="check" size={17} />}
              </button>
            ))}
          </div>
        </section>

        <section className="setup-section setup-section-divider">
          <div className="section-title-row">
            <span className="section-step">03</span>
            <div><h2>Choose your session length</h2><p>There’s no rush. Make this session yours.</p></div>
          </div>
          <div className="question-count-row">
            {questionCounts.map((count) => (
              <button
                className={`count-option${selection.questionCount === count ? ' selected' : ''}`}
                key={count}
                onClick={() => setSelection((current) => ({ ...current, questionCount: count }))}
                type="button"
                aria-pressed={selection.questionCount === count}
              >
                <strong>{count}</strong><span>questions</span>
              </button>
            ))}
          </div>
        </section>

        {generationError && (
          <div className="api-error" role="alert">
            <strong>Couldn’t generate questions</strong>
            <span>{generationError}</span>
          </div>
        )}
        <div className="setup-submit-row">
          <span><Icon name="clock" size={16} /> About {selection.questionCount * 2}–{selection.questionCount * 3} minutes</span>
          <button className="button button-primary button-large" type="submit" disabled={isGenerating}>
            {isGenerating ? 'Generating questions…' : 'Start interview'}
            {!isGenerating && <Icon name="arrow" size={18} />}
          </button>
        </div>
      </form>
    </div>
  )
}

export default SetupPage
