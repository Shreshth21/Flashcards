import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import { installIosViewportFix } from './lib/iosViewportFix'
import { migrateSettings } from './data/actions'
import { startSync } from './sync'

void migrateSettings().finally(() => void startSync())
installIosViewportFix()

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
