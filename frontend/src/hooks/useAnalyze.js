// src/hooks/useAnalyze.js
import { useState, useCallback } from 'react'
import { api } from '../lib/api'

export function useAnalyze() {
  const [result, setResult]     = useState(null)
  const [loading, setLoading]   = useState(false)
  const [error, setError]       = useState(null)
  const [phase, setPhase]       = useState(0)   // 0 = idle, 1-5 = running phase

  const analyze = useCallback(async (firText, severityHint = 5) => {
    setLoading(true)
    setError(null)
    setResult(null)
    setPhase(1)

    // Simulate phase progression for UX feedback
    const phaseTimer = setInterval(() => {
      setPhase(p => (p < 5 ? p + 1 : p))
    }, 800)

    try {
      const data = await api.analyze({
        fir_text: firText,
        severity_hint: severityHint,
      })
      clearInterval(phaseTimer)
      setPhase(5)
      setResult(data)
    } catch (err) {
      clearInterval(phaseTimer)
      setError(err.message)
    } finally {
      setLoading(false)
      setPhase(0)
    }
  }, [])

  const reset = useCallback(() => {
    setResult(null)
    setError(null)
    setPhase(0)
  }, [])

  return { result, loading, error, phase, analyze, reset }
}
