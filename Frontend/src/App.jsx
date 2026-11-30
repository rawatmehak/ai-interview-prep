import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import AppShell from './components/AppShell.jsx'
import InterviewProvider from './context/InterviewProvider.jsx'
import FeedbackPage from './pages/FeedbackPage.jsx'
import HistoryPage from './pages/HistoryPage.jsx'
import HomePage from './pages/HomePage.jsx'
import PracticePage from './pages/PracticePage.jsx'
import ResultsPage from './pages/ResultsPage.jsx'
import SetupPage from './pages/SetupPage.jsx'
import './App.css'

function App() {
  return (
    <BrowserRouter>
      <InterviewProvider>
        <Routes>
          <Route element={<AppShell />}>
            <Route index element={<HomePage />} />
            <Route path="setup" element={<SetupPage />} />
            <Route path="practice" element={<PracticePage />} />
            <Route path="feedback" element={<FeedbackPage />} />
            <Route path="results" element={<ResultsPage />} />
            <Route path="history" element={<HistoryPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </InterviewProvider>
    </BrowserRouter>
  )
}

export default App
