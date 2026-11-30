import { Outlet, useLocation } from 'react-router-dom'
import Icon from './Icon.jsx'
import Sidebar from './Sidebar.jsx'

const pageTitles = {
  '/': 'Overview',
  '/setup': 'Interview setup',
  '/practice': 'Practice session',
  '/feedback': 'Answer feedback',
  '/results': 'Session results',
  '/history': 'Interview history',
}

function AppShell() {
  const { pathname } = useLocation()
  const title = pageTitles[pathname] ?? 'AI Interview Prep'

  return (
    <div className="app-shell">
      <Sidebar />
      <div className="workspace">
        <header className="topbar">
          <div className="topbar-heading">
            <span>AI INTERVIEW PREP</span>
            <strong>{title}</strong>
          </div>
          <div className="topbar-right">
            <span className="api-indicator">
              <span className="status-dot" />
              API mode
            </span>
            <div className="topbar-avatar" aria-label="Alex Morgan">A</div>
          </div>
        </header>
        <main className="page-content">
          <Outlet />
        </main>
        <footer className="app-footer">
          <span>Built for your next great conversation.</span>
          <span><Icon name="spark" size={14} /> Practice with purpose</span>
        </footer>
      </div>
    </div>
  )
}

export default AppShell
