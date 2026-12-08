import { lazy, Suspense } from 'react'
import { BrowserRouter, Navigate, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import { useRegisterSW } from 'virtual:pwa-register/react'
import { IconCards, IconList, IconSettings, IconStats, IconTarget } from './components/icons'
import { ResetPassword } from './screens/Account'
import { useSyncLabel } from './sync/useSyncLabel'
import Today from './screens/Today'

// Everything but the start screen loads in its own chunk (precached, so it still works offline).
const Browse = lazy(() => import('./screens/Browse'))
const Import = lazy(() => import('./screens/Import'))
const ProblemPage = lazy(() => import('./screens/ProblemPage'))
const Review = lazy(() => import('./screens/Review'))
const SettingsScreen = lazy(() => import('./screens/Settings'))
const Stats = lazy(() => import('./screens/Stats'))
const ChapterPage = lazy(() => import('./screens/sd/ChapterPage'))
const ReviewSD = lazy(() => import('./screens/sd/ReviewSD'))
const Practice = lazy(() => import('./screens/Practice'))
const PatternDrill = lazy(() => import('./screens/PatternDrill'))
const EstimationDrill = lazy(() => import('./screens/EstimationDrill'))
const PatternPage = lazy(() => import('./screens/PatternPage'))
import { DECKS, useDeck } from './data/deck'
import { SD_DECK } from './content/sd'

const tabs = [
  { to: '/', label: 'Revise', Icon: IconCards },
  { to: '/practice', label: 'Practice', Icon: IconTarget },
  { to: '/browse', label: 'Browse', Icon: IconList },
  { to: '/stats', label: 'Stats', Icon: IconStats },
  { to: '/settings', label: 'Settings', Icon: IconSettings },
]

function TabBar() {
  return (
    <nav aria-label="Main" className="pb-safe fixed inset-x-0 bottom-0 z-40 border-t border-line bg-[#13161C]/95 backdrop-blur md:hidden">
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

/** Left sidebar on tablets and laptops (md and up). */
function SideNav() {
  const deck = useDeck()
  return (
    <nav aria-label="Main" className="fixed inset-y-0 left-0 z-40 hidden w-56 flex-col gap-1 border-r border-line bg-[#13161C] px-3 py-6 md:flex">
      <div className="mb-6 flex items-center gap-2.5 px-3">
        <img src="/favicon.svg" alt="" className="h-8 w-8" />
        <div className="flex flex-col leading-tight">
          <span className="text-[15px] font-bold">Flashcards</span>
          <span className="text-xs text-muted">{DECKS.find((d) => d.id === deck)?.label}</span>
        </div>
      </div>
      {tabs.map(({ to, label, Icon }) => (
        <NavLink
          key={to}
          to={to}
          end={to === '/'}
          className={({ isActive }) =>
            `flex h-11 items-center gap-3 rounded-xl px-3 text-sm font-medium transition-colors ${
              isActive ? 'bg-surface-2 text-ink' : 'text-muted hover:bg-surface hover:text-ink'
            }`
          }
        >
          <Icon size={20} />
          {label}
        </NavLink>
      ))}
      <NavLink
        to={deck === SD_DECK ? '/review/sd' : '/review'}
        end
        className="mt-4 flex h-11 items-center justify-center rounded-xl bg-accent text-sm font-bold text-bg transition hover:brightness-110"
      >
        Start review
      </NavLink>
      <p className="mt-auto px-3 text-xs leading-relaxed text-muted">
        <SyncNote /> Shortcuts in review: <kbd className="font-mono">Space</kbd> reveal,{' '}
        <kbd className="font-mono">1</kbd>–<kbd className="font-mono">4</kbd> rate.
      </p>
    </nav>
  )
}

function SyncNote() {
  return <span className="block pb-2">{useSyncLabel()}</span>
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
  // Reviews and drills take the whole screen.
  const inReview = pathname.startsWith('/review') || pathname.startsWith('/practice/')
  const showTabs = !inReview && !pathname.startsWith('/p/') && !pathname.startsWith('/sd/') && !pathname.startsWith('/pattern/') && !pathname.startsWith('/import')
  return (
    <div className={`${showTabs ? 'pb-24 md:pb-0' : ''} ${inReview ? '' : 'md:pl-56'}`}>
      <UpdateBar />
      <Suspense fallback={null}>
      <Routes>
        <Route path="/" element={<Today />} />
        <Route path="/browse" element={<Browse />} />
        <Route path="/stats" element={<Stats />} />
        <Route path="/settings" element={<SettingsScreen />} />
        <Route path="/import" element={<Import />} />
        <Route path="/review" element={<Review />} />
        <Route path="/review/sd" element={<ReviewSD />} />
        <Route path="/revise" element={<Navigate to="/" replace />} />
        <Route path="/practice" element={<Practice />} />
        <Route path="/practice/patterns" element={<PatternDrill />} />
        <Route path="/practice/estimation" element={<EstimationDrill />} />
        <Route path="/pattern/:id" element={<PatternPage />} />
        <Route path="/sd/:slug" element={<ChapterPage />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        <Route path="/p/:slug" element={<ProblemPage />} />
        <Route path="*" element={<Today />} />
      </Routes>
      </Suspense>
      {showTabs && <TabBar />}
      {!inReview && <SideNav />}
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
