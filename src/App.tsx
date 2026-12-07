import { BrowserRouter, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import { useRegisterSW } from 'virtual:pwa-register/react'
import { IconList, IconSettings, IconStats, IconToday } from './components/icons'
import Browse from './screens/Browse'
import ProblemPage from './screens/ProblemPage'
import Review from './screens/Review'
import SettingsScreen from './screens/Settings'
import Stats from './screens/Stats'
import Today from './screens/Today'

const tabs = [
  { to: '/', label: 'Today', Icon: IconToday },
  { to: '/browse', label: 'Browse', Icon: IconList },
  { to: '/stats', label: 'Stats', Icon: IconStats },
  { to: '/settings', label: 'Settings', Icon: IconSettings },
]

function TabBar() {
  return (
    <nav aria-label="Main" className="pb-safe fixed inset-x-0 bottom-0 z-40 border-t border-line bg-[#13161C]/95 backdrop-blur">
      <div className="mx-auto flex max-w-[480px]">
        {tabs.map(({ to, label, Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `flex flex-1 flex-col items-center gap-1 pt-2 pb-1 text-[11px] ${isActive ? 'text-ink' : 'text-muted'}`
            }
          >
            <Icon size={22} />
            {label}
          </NavLink>
        ))}
      </div>
    </nav>
  )
}

function UpdateBar() {
  const {
    needRefresh: [needRefresh, setNeedRefresh],
    updateServiceWorker,
  } = useRegisterSW()
  if (!needRefresh) return null
  return (
    <div className="fixed inset-x-3 top-3 z-50 mx-auto flex max-w-[456px] items-center gap-3 rounded-2xl border border-line-2 bg-surface px-4 py-3 shadow-lg">
      <span className="flex-1 text-sm">A new version is available.</span>
      <button type="button" onClick={() => setNeedRefresh(false)} className="h-10 px-2 text-sm text-muted">
        Later
      </button>
      <button type="button" onClick={() => updateServiceWorker(true)} className="h-10 rounded-lg bg-accent px-3 text-sm font-semibold text-bg">
        Reload
      </button>
    </div>
  )
}

function Shell() {
  const { pathname } = useLocation()
  const showTabs = !pathname.startsWith('/review') && !pathname.startsWith('/p/')
  return (
    <div className={showTabs ? 'pb-24' : ''}>
      <UpdateBar />
      <Routes>
        <Route path="/" element={<Today />} />
        <Route path="/browse" element={<Browse />} />
        <Route path="/stats" element={<Stats />} />
        <Route path="/settings" element={<SettingsScreen />} />
        <Route path="/review" element={<Review />} />
        <Route path="/p/:slug" element={<ProblemPage />} />
        <Route path="*" element={<Today />} />
      </Routes>
      {showTabs && <TabBar />}
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Shell />
    </BrowserRouter>
  )
}
