import { NavLink } from 'react-router-dom'
import Icon from './Icon.jsx'

const navigation = [
  { label: 'Overview', to: '/', icon: 'grid', end: true },
  { label: 'New interview', to: '/setup', icon: 'spark' },
  { label: 'Interview history', to: '/history', icon: 'clock' },
]

function Sidebar() {
  return (
    <aside className="sidebar">
      <NavLink className="brand" to="/" aria-label="AI Interview Prep home">
        <span className="brand-mark">
          <Icon name="spark" size={21} />
        </span>
        <span className="brand-name">
          <strong>interview</strong>
          <span>PREP STUDIO</span>
        </span>
      </NavLink>

      <div className="sidebar-section-label">WORKSPACE</div>
      <nav className="sidebar-nav" aria-label="Main navigation">
        {navigation.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) =>
              `nav-link${isActive ? ' nav-link-active' : ''}`
            }
          >
            <Icon name={item.icon} size={19} />
            <span>{item.label}</span>
            {item.label === 'New interview' && (
              <span className="nav-shortcut">NEW</span>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-tip">
        <div className="tip-icon">
          <Icon name="trophy" size={18} />
        </div>
        <strong>Small steps, big growth.</strong>
        <p>Practice a little today. Show up stronger tomorrow.</p>
        <div className="tip-progress">
          <span />
        </div>
        <small>Your practice journey</small>
      </div>

      <div className="sidebar-profile">
        <div className="profile-avatar">A</div>
        <div className="profile-copy">
          <strong>Alex Morgan</strong>
          <span>Candidate workspace</span>
        </div>
        <span className="profile-menu" aria-hidden="true">···</span>
      </div>
    </aside>
  )
}

export default Sidebar
