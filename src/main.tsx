import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import { installIosViewportFix } from './lib/iosViewportFix'
import { migrateSettings } from './data/actions'
import { addMissingChapterCards } from './data/sd'
import { startSync } from './sync'

// New cards in chapters already read (e.g. "Ask first") join the review pool before the first sync.
void migrateSettings()
  .then(() => addMissingChapterCards())
  .finally(() => void startSync())
installIosViewportFix()

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
