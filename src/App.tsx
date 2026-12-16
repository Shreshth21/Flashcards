import { lazy, Suspense, useEffect } from 'react'
import { BrowserRouter, Link, Navigate, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import { useRegisterSW } from 'virtual:pwa-register/react'
import { IconCards, IconList, IconSettings, IconStats, IconTarget } from './components/icons'
import { ResetPassword } from './screens/Account'
import { useSyncLabel } from './sync/useSyncLabel'
import Today from './screens/Today'
import { BrowseSplit } from './components/BrowseSplit'

// Everything but the start screen loads in its own chunk (precached, so it still works offline).
const loadBrowse = () => import('./screens/Browse')
const Browse = lazy(loadBrowse)
const loadImport = () => import('./screens/Import')
const Import = lazy(loadImport)
const loadProblemPage = () => import('./screens/ProblemPage')
const ProblemPage = lazy(loadProblemPage)
const loadReview = () => import('./screens/Review')
const Review = lazy(loadReview)
const loadSettingsScreen = () => import('./screens/Settings')
const SettingsScreen = lazy(loadSettingsScreen)
const loadStats = () => import('./screens/Stats')
const Stats = lazy(loadStats)
const loadChapterPage = () => import('./screens/sd/ChapterPage')
const ChapterPage = lazy(loadChapterPage)
const loadReviewSD = () => import('./screens/sd/ReviewSD')
const ReviewSD = lazy(loadReviewSD)
const loadPractice = () => import('./screens/Practice')
const Practice = lazy(loadPractice)
const loadPatternDrill = () => import('./screens/PatternDrill')
const PatternDrill = lazy(loadPatternDrill)
const loadLldDrill = () => import('./screens/lld/LldDrill')
const LldDrill = lazy(loadLldDrill)
const loadEstimationDrill = () => import('./screens/EstimationDrill')
const EstimationDrill = lazy(loadEstimationDrill)
const loadPatternPage = () => import('./screens/PatternPage')
const PatternPage = lazy(loadPatternPage)
const loadTopicPage = () => import('./screens/TopicPage')
const TopicPage = lazy(loadTopicPage)
import { DECKS, useDeck } from './data/deck'
import { prefetchCommon, prefetchPace } from './data/hooks'
import { SD_DECK } from './content/sd'
import { LLD_DECK, lld } from './content/lld'
import { TECH_DECK, tech } from './content/tech'
import { useScrollRestoration } from './lib/scroll'
import { Button, buttonClass, KeyHints, Toast } from './components/ui'
import { DeckSwitcher } from './components/DeckSwitcher'
import { usePlan } from './data/usePlan'
import { autoCheckOnResume, connectServiceWorker } from './lib/appUpdate'

const tabs = [
  { to: '/', label: 'Revise', Icon: IconCards },
  { to: '/practice', label: 'Practice', Icon: IconTarget },
  { to: '/browse', label: 'Browse', Icon: IconList },
  { to: '/stats', label: 'Stats', Icon: IconStats },
  { to: '/settings', label: 'Settings', Icon: IconSettings },
]

function TabBar() {
  return (
    <nav aria-label="Main" className="pb-safe fixed inset-x-0 bottom-0 z-nav border-t border-border bg-surface/95 backdrop-blur lg:hidden">
      <div className="mx-auto flex max-w-phone">
        {tabs.map(({ to, label, Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `flex flex-1 flex-col items-center gap-1 pt-2 pb-1 text-micro font-normal ${isActive ? 'text-text' : 'text-text-muted'}`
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

/** Left sidebar on laptops (lg and up): the app, the deck, the five sections and Start review. */
function SideNav() {
  const deck = useDeck()
  const plan = usePlan(deck)
  const { pathname } = useLocation()
  // Problem, chapter and pattern pages belong to Browse.
  const inBrowse = /^\/(p|sd|lld|tech|pattern)\//.test(pathname)
  const left = plan?.remaining.length
  const today =
    plan === undefined ? '\u00a0' : left ? (
      <>
        <span className="font-semibold text-text tabular-nums">{left}</span> {left === 1 ? 'card' : 'cards'} left today
      </>
    ) : plan.slugs.length ? (
      'All done for today'
    ) : (
      'Nothing due today'
    )
  return (
    <nav aria-label="Main" className="fixed inset-y-0 left-0 z-nav hidden w-60 flex-col border-r border-border bg-surface px-3 py-6 lg:flex">
      {/* The app name goes home (Revise), like a site logo. */}
      <Link to="/" aria-label="Flashcards: go to Revise" className="mb-5 flex items-center gap-3 rounded-control px-3 py-1 transition-colors hover:bg-surface-2">
        <img src="/favicon.svg" alt="" className="h-8 w-8" />
        <span className="text-heading text-text">Flashcards</span>
      </Link>
      <div className="mb-5 px-1">
        <DeckSwitcher block />
      </div>
      <div className="flex flex-col gap-1">
        {tabs.map(({ to, label, Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `flex h-11 items-center gap-3 rounded-control px-3 text-body transition-colors ${
                isActive || (to === '/browse' && inBrowse) ? 'bg-surface-2 font-semibold text-text' : 'text-text-muted hover:bg-surface-2 hover:text-text'
              }`
            }
          >
            <Icon size={20} />
            {label}
          </NavLink>
        ))}
      </div>
      <div className="mt-5 flex flex-col gap-2">
        <NavLink to={deck === SD_DECK ? '/review/sd' : deck === LLD_DECK ? '/review/lld' : deck === TECH_DECK ? '/review/tech' : '/review'} end className={buttonClass({ block: true })}>
          Start review
        </NavLink>
        <p className="px-3 text-small text-text-muted">{today}</p>
      </div>
      <div className="mt-auto flex flex-col gap-3 px-3 text-small text-text-muted">
        <p>{useSyncLabel()}</p>
        <div className="flex flex-col gap-2">
          <p>In a review</p>
          <KeyHints
            align="start"
            keys={[
              ['Space', 'reveal'],
              ['1–4', 'rate'],
              ['←→', 'step'],
              ['Esc', 'end'],
            ]}
          />
        </div>
      </div>
    </nav>
  )
}

function UpdateBar() {
  const {
    needRefresh: [needRefresh, setNeedRefresh],
    updateServiceWorker,
  } = useRegisterSW({ onRegisteredSW: (_url, registration) => connectServiceWorker({ registration }) })
  // Settings → About checks for updates and applies them through the same worker and Reload.
  useEffect(() => connectServiceWorker({ needRefresh, apply: () => updateServiceWorker(true) }), [needRefresh, updateServiceWorker])
  // iOS rarely looks for a new service worker on its own: look when the app comes back, at most once an hour.
  useEffect(() => {
    const onResume = () => {
      if (document.visibilityState === 'visible') autoCheckOnResume()
    }
    document.addEventListener('visibilitychange', onResume)
    window.addEventListener('pageshow', onResume)
    return () => {
      document.removeEventListener('visibilitychange', onResume)
      window.removeEventListener('pageshow', onResume)
    }
  }, [])
  if (!needRefresh) return null
  return (
    <Toast
      actions={
        <>
          <Button variant="ghost" muted size="sm" onClick={() => setNeedRefresh(false)}>
            Later
          </Button>
          <Button size="sm" onClick={() => updateServiceWorker(true)}>
            Reload
          </Button>
        </>
      }
    >
      A new version is available.
    </Toast>
  )
}

// Fetch every screen's code shortly after start-up, so opening a tab never shows a blank frame.
const ALL_SCREENS = [loadBrowse, loadImport, loadProblemPage, loadReview, loadSettingsScreen, loadStats, loadChapterPage, loadReviewSD, loadPractice, loadPatternDrill, loadEstimationDrill, loadLldDrill, loadPatternPage, loadTopicPage]

function Shell() {
  const { pathname } = useLocation()
  useScrollRestoration()
  useEffect(() => {
    const t = setTimeout(() => {
      ALL_SCREENS.forEach((load) => void load())
      void prefetchCommon(DECKS.map((d) => d.id)).then(() => prefetchPace(DECKS.map((d) => d.id)))
    }, 800)
    return () => clearTimeout(t)
  }, [])
  // Reviews and drills take the whole screen.
  const inReview = pathname.startsWith('/review') || pathname.startsWith('/practice/')
  const showTabs = !inReview && !pathname.startsWith('/p/') && !pathname.startsWith('/sd/') && !pathname.startsWith('/lld/') && !pathname.startsWith('/tech/') && !pathname.startsWith('/pattern/') && !pathname.startsWith('/import')
  return (
    <div className={`${showTabs ? 'pb-24 lg:pb-0' : ''} ${inReview ? '' : 'lg:pl-60'}`}>
      <UpdateBar />
      <Suspense fallback={null}>
      <Routes>
        <Route path="/" element={<Today />} />
        <Route element={<BrowseSplit list={<Browse />} />}>
          <Route path="/browse" element={<Browse />} />
          <Route path="/pattern/:id" element={<PatternPage />} />
          <Route path="/topic/:id" element={<TopicPage />} />
          <Route path="/sd/:slug" element={<ChapterPage />} />
          <Route path="/lld/:slug" element={<ChapterPage key="lld" deck={lld} />} />
          <Route path="/tech/:slug" element={<ChapterPage key="tech" deck={tech} />} />
          <Route path="/p/:slug" element={<ProblemPage />} />
        </Route>
        <Route path="/stats" element={<Stats />} />
        <Route path="/settings" element={<SettingsScreen />} />
        <Route path="/import" element={<Import />} />
        <Route path="/review" element={<Review />} />
        <Route path="/review/sd" element={<ReviewSD />} />
        <Route path="/review/lld" element={<ReviewSD key="lld" deck={lld} />} />
        <Route path="/review/tech" element={<ReviewSD key="tech" deck={tech} />} />
        <Route path="/practice/lld" element={<LldDrill />} />
        <Route path="/revise" element={<Navigate to="/" replace />} />
        <Route path="/practice" element={<Practice />} />
        <Route path="/practice/patterns" element={<PatternDrill />} />
        <Route path="/practice/estimation" element={<EstimationDrill />} />
        <Route path="/reset-password" element={<ResetPassword />} />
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
