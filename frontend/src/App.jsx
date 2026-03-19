// src/App.jsx
import { useEffect, useState } from 'react'
import { api } from './lib/api'
import { useAnalyze } from './hooks/useAnalyze'

import Navbar           from './components/layout/Navbar'
import Footer           from './components/layout/Footer'
import Hero             from './components/ui/Hero'
import FIRInput         from './components/ui/FIRInput'
import PhaseProgress    from './components/pipeline/PhaseProgress'
import ResultsDashboard from './components/ui/ResultsDashboard'
import PipelineSection  from './components/pipeline/PipelineSection'
import AboutSection     from './components/ui/AboutSection'
import ErrorBanner      from './components/ui/ErrorBanner'

export default function App() {
  const [apiStatus, setApiStatus] = useState('checking')
  const { result, loading, error, phase, analyze, reset } = useAnalyze()

  // Poll API health on mount
  useEffect(() => {
    api.health()
      .then(() => setApiStatus('healthy'))
      .catch(() => setApiStatus('error'))
  }, [])

  const handleAnalyze = (text, severity) => {
    analyze(text, severity)
    // Scroll to progress area
    setTimeout(() => {
      document.getElementById('progress-anchor')?.scrollIntoView({ behavior: 'smooth' })
    }, 100)
  }

  return (
    <div className="min-h-screen bg-[#080c12] text-[#f0f4ff]">
      <Navbar apiStatus={apiStatus} />

      <main>
        {/* ── Hero ──────────────────────────────── */}
        <Hero />

        {/* ── FIR Input form ────────────────────── */}
        <FIRInput
          onAnalyze={handleAnalyze}
          loading={loading}
          onReset={reset}
          hasResult={!!result}
        />

        {/* ── Scroll anchor for progress ─────────── */}
        <div id="progress-anchor" />

        {/* ── Phase progress (while loading) ─────── */}
        {loading && <PhaseProgress currentPhase={phase} />}

        {/* ── Error ──────────────────────────────── */}
        {error && !loading && (
          <ErrorBanner message={error} onRetry={() => reset()} />
        )}

        {/* ── Results ────────────────────────────── */}
        {result && !loading && <ResultsDashboard result={result} />}

        {/* ── Pipeline explainer ─────────────────── */}
        <PipelineSection />

        {/* ── About / Team / Metrics ─────────────── */}
        <AboutSection />
      </main>

      <Footer />
    </div>
  )
}
