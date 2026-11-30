import { Link } from 'react-router-dom'
import Icon from '../components/Icon.jsx'
import PageHeading from '../components/PageHeading.jsx'

const features = [
  {
    icon: 'spark',
    title: 'Practice with purpose',
    copy: 'Focused prompts help you turn preparation into progress.',
  },
  {
    icon: 'file',
    title: 'Get clear feedback',
    copy: 'See what is working and where to make your next improvement.',
  },
  {
    icon: 'trophy',
    title: 'Build confidence',
    copy: 'Track your sessions and walk into every interview ready.',
  },
]

function HomePage() {
  return (
    <div className="home-page">
      <section className="hero-panel">
        <div className="hero-copy">
          <div className="hero-kicker">
            <span className="hero-kicker-dot" />
            YOUR NEXT OPPORTUNITY STARTS HERE
          </div>
          <h1>
            Show up as your
            <br />
            <span>best self.</span>
          </h1>
          <p>
            A calmer, smarter way to prepare for the conversations that move
            your career forward.
          </p>
          <div className="hero-actions">
            <Link className="button button-primary button-large" to="/setup">
              Start interview
              <Icon name="arrow" size={18} />
            </Link>
            <Link className="text-link" to="/history">
              View your progress
              <Icon name="chevron" size={16} />
            </Link>
          </div>
          <div className="hero-social-proof">
            <div className="avatar-stack" aria-hidden="true">
              <span>J</span><span>M</span><span>K</span><span>+</span>
            </div>
            <span><strong>One question at a time.</strong> You’ve got this.</span>
          </div>
        </div>
        <div className="hero-visual" aria-hidden="true">
          <div className="orbit orbit-one" />
          <div className="orbit orbit-two" />
          <div className="hero-core">
            <div className="core-glow" />
            <Icon name="brain" size={54} />
            <span>READY WHEN<br />YOU ARE</span>
          </div>
          <div className="floating-card card-focus">
            <span className="floating-icon purple"><Icon name="spark" size={17} /></span>
            <span><strong>Focused practice</strong><small>One step at a time</small></span>
          </div>
          <div className="floating-card card-progress">
            <span className="progress-mini-icon"><Icon name="trophy" size={17} /></span>
            <span><strong>Keep growing</strong><small>Your next session awaits</small></span>
            <span className="mini-arrow"><Icon name="arrow" size={15} /></span>
          </div>
          <span className="visual-spark spark-a">✳</span>
          <span className="visual-spark spark-b">✦</span>
        </div>
      </section>

      <div className="welcome-strip">
        <div>
          <span className="welcome-icon"><Icon name="spark" size={17} /></span>
          <p><strong>Welcome to your practice space</strong><span>Everything you need to feel prepared, all in one place.</span></p>
        </div>
        <Link to="/setup">Set up an interview <Icon name="arrow" size={15} /></Link>
      </div>

      <section className="feature-section">
        <PageHeading
          eyebrow="A BETTER WAY TO PREPARE"
          title="Confidence is a skill. Practice it."
          description="Build a routine that helps you think clearly and communicate with confidence."
        />
        <div className="feature-grid">
          {features.map((feature, index) => (
            <article className="feature-card" key={feature.title}>
              <div className={`feature-icon feature-icon-${index}`}>
                <Icon name={feature.icon} size={20} />
              </div>
              <h3>{feature.title}</h3>
              <p>{feature.copy}</p>
              <span className="feature-number">0{index + 1}</span>
            </article>
          ))}
        </div>
      </section>
    </div>
  )
}

export default HomePage
