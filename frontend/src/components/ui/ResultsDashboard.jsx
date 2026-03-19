// src/components/ui/ResultsDashboard.jsx
import { Clock, CheckCircle, AlertTriangle, Info } from 'lucide-react'

// ── helpers ──────────────────────────────────────────────────────────────────

const priorityStyle = {
  HIGH:   { bg: 'bg-red-500/10',    border: 'border-red-500/30',    text: 'text-red-400',    dot: 'bg-red-400' },
  MEDIUM: { bg: 'bg-yellow-500/10', border: 'border-yellow-500/30', text: 'text-yellow-400', dot: 'bg-yellow-400' },
  LOW:    { bg: 'bg-green-500/10',  border: 'border-green-500/30',  text: 'text-green-400',  dot: 'bg-green-400' },
}

const crimeColor = {
  Theft:      'text-red-400',
  Assault:    'text-orange-400',
  Cybercrime: 'text-blue-400',
  Fraud:      'text-yellow-400',
  Burglary:   'text-purple-400',
}

function Card({ children, className = '' }) {
  return (
    <div className={`bg-[#111827] border border-[#1e2d40] rounded-2xl p-5 ${className}`}>
      {children}
    </div>
  )
}

function Label({ children, color = 'text-accent-blue' }) {
  return (
    <p className={`font-mono text-[0.65rem] tracking-[0.14em] uppercase mb-2 ${color}`}>
      {children}
    </p>
  )
}

// ── main component ────────────────────────────────────────────────────────────

export default function ResultsDashboard({ result }) {
  const p = priorityStyle[result.priority] || priorityStyle.MEDIUM

  return (
    <div id="results" className="max-w-5xl mx-auto px-6 pb-24 space-y-6">

      {/* ── Header bar ────────────────────────────────────── */}
      <div className="flex flex-wrap items-center justify-between gap-4 py-4 border-b border-[#1e2d40]">
        <div>
          <p className="font-mono text-[0.7rem] tracking-widest text-accent-blue uppercase mb-1">
            02 — Results
          </p>
          <h2 className="font-syne text-2xl font-extrabold">
            Case <span className="text-accent-blue">#{result.case_id}</span>
          </h2>
        </div>
        <div className="flex items-center gap-4 font-mono text-xs text-[#8494a7]">
          <span className="flex items-center gap-1.5">
            <CheckCircle size={12} className="text-green-400" />
            Pipeline Complete
          </span>
          <span className="flex items-center gap-1.5">
            <Clock size={12} />
            {result.total_duration_ms.toFixed(0)} ms
          </span>
        </div>
      </div>

      {/* ── Row 1: Summary + Crime Type + Priority ─────────── */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">

        {/* Summary — spans 2 cols */}
        <Card className="md:col-span-2">
          <Label>Phase 1 — Summary</Label>
          <p className="text-[#f0f4ff] text-sm leading-7 italic font-mono">
            "{result.summary}"
          </p>
        </Card>

        {/* Crime Type */}
        <Card>
          <Label>Phase 2 — Crime Type</Label>
          <div className={`font-syne text-2xl font-extrabold mb-2 ${crimeColor[result.crime_type] || 'text-accent-blue'}`}>
            {result.crime_type}
          </div>
          <div className="flex items-center gap-1.5 mb-4">
            <div className="flex-1 h-1.5 bg-[#1e2d40] rounded-full overflow-hidden">
              <div
                className="h-full rounded-full bg-accent-blue transition-all duration-1000"
                style={{ width: `${(result.classification_confidence * 100).toFixed(0)}%` }}
              />
            </div>
            <span className="font-mono text-xs text-accent-blue">
              {(result.classification_confidence * 100).toFixed(1)}%
            </span>
          </div>

          {/* All scores mini bars */}
          <div className="space-y-1">
            {Object.entries(result.classification_scores)
              .sort((a, b) => b[1] - a[1])
              .map(([crime, score]) => (
                <div key={crime} className="flex items-center gap-2">
                  <span className="font-mono text-[0.6rem] text-[#8494a7] w-16 truncate">{crime}</span>
                  <div className="flex-1 h-1 bg-[#1e2d40] rounded-full overflow-hidden">
                    <div
                      className="h-full rounded-full bg-accent-blue/50"
                      style={{ width: `${(score * 100).toFixed(0)}%` }}
                    />
                  </div>
                  <span className="font-mono text-[0.6rem] text-[#8494a7]">{(score * 100).toFixed(0)}%</span>
                </div>
              ))}
          </div>
        </Card>
      </div>

      {/* ── Row 2: IPC Sections + Priority ─────────────────── */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

        {/* IPC Sections */}
        <Card>
          <Label color="text-purple-400">Phase 5 — IPC Sections</Label>
          <div className="flex flex-wrap gap-2 mb-4">
            {result.ipc_sections.map(ipc => (
              <span
                key={ipc}
                className="font-mono text-sm px-3 py-1.5 rounded-lg bg-purple-500/10 border border-purple-500/30 text-purple-300"
              >
                {ipc}
              </span>
            ))}
          </div>
          {/* Probability breakdown */}
          <div className="space-y-1.5 border-t border-[#1e2d40] pt-3">
            {Object.entries(result.ipc_probabilities)
              .sort((a, b) => b[1] - a[1])
              .slice(0, 6)
              .map(([ipc, prob]) => (
                <div key={ipc} className="flex items-center gap-2">
                  <span className="font-mono text-[0.65rem] text-[#8494a7] w-16">{ipc}</span>
                  <div className="flex-1 h-1.5 bg-[#1e2d40] rounded-full overflow-hidden">
                    <div
                      className="h-full rounded-full bg-purple-500/60 transition-all duration-1000"
                      style={{ width: `${(prob * 100).toFixed(0)}%` }}
                    />
                  </div>
                  <span className="font-mono text-[0.62rem] text-[#8494a7]">{(prob * 100).toFixed(0)}%</span>
                </div>
              ))}
          </div>
        </Card>

        {/* Priority */}
        <Card className={`${p.bg} border ${p.border}`}>
          <Label color={p.text}>Phase 4 — Priority</Label>
          <div className="flex items-center gap-3 mb-3">
            <div className={`w-3 h-3 rounded-full ${p.dot} animate-pulse`} />
            <span className={`font-syne text-3xl font-extrabold ${p.text}`}>
              {result.priority}
            </span>
          </div>
          <p className="font-mono text-xs text-[#8494a7] leading-6">
            {result.priority_reason}
          </p>
        </Card>
      </div>

      {/* ── Row 3: Similar Cases ────────────────────────────── */}
      <Card>
        <Label color="text-cyan-400">Phase 3 — Similar Past Cases</Label>
        {result.similar_cases.length === 0 ? (
          <div className="flex items-center gap-2 text-[#8494a7] font-mono text-xs py-4">
            <Info size={13} />
            No similar cases found. Build the FAISS index by running{' '}
            <code className="px-1.5 py-0.5 bg-[#0d1420] rounded text-accent-blue">
              python scripts/train_models.py --task index
            </code>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {result.similar_cases.map((c, i) => {
              const cp = priorityStyle[c.priority] || priorityStyle.LOW
              return (
                <div
                  key={c.case_id}
                  className="p-4 bg-[#0d1420] rounded-xl border border-[#1e2d40] hover:border-accent-cyan/30 transition-colors"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-mono text-[0.65rem] text-accent-cyan">#{c.case_id}</span>
                    <span className="font-mono text-[0.6rem] text-[#8494a7]">
                      {(c.similarity_score * 100).toFixed(0)}% match
                    </span>
                  </div>
                  <p className="text-[#f0f4ff] text-xs leading-5 mb-2 line-clamp-3">
                    {c.summary}
                  </p>
                  <div className="flex flex-wrap gap-1 mb-2">
                    {c.ipc_sections.map(s => (
                      <span key={s} className="font-mono text-[0.58rem] px-1.5 py-0.5 bg-purple-500/10 border border-purple-500/20 text-purple-300 rounded">
                        {s}
                      </span>
                    ))}
                  </div>
                  <div className="flex items-center justify-between">
                    <span className={`font-mono text-[0.62rem] ${crimeColor[c.crime_type] || 'text-[#8494a7]'}`}>
                      {c.crime_type}
                    </span>
                    <span className={`font-mono text-[0.6rem] px-1.5 py-0.5 rounded ${cp.bg} ${cp.text}`}>
                      {c.priority}
                    </span>
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </Card>

      {/* ── Row 4: Phase Breakdown timing ───────────────────── */}
      <Card>
        <Label>Phase Breakdown — Timing</Label>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
          {result.phase_breakdown.map(p => (
            <div
              key={p.phase}
              className="text-center p-3 bg-[#0d1420] rounded-xl border border-[#1e2d40]"
            >
              <div className="font-mono text-[0.6rem] text-accent-blue mb-1">P{p.phase}</div>
              <div className="font-syne font-bold text-sm text-[#f0f4ff]">{p.duration_ms.toFixed(0)}ms</div>
              <div className="font-mono text-[0.58rem] text-[#8494a7] mt-0.5 truncate">{p.name}</div>
              <div className={`font-mono text-[0.56rem] mt-1 ${p.status === 'success' ? 'text-green-400' : p.status === 'fallback' ? 'text-yellow-400' : 'text-red-400'}`}>
                {p.status}
              </div>
            </div>
          ))}
        </div>
      </Card>

      {/* Disclaimer */}
      <div className="flex items-start gap-3 p-4 rounded-xl bg-yellow-500/5 border border-yellow-500/15">
        <AlertTriangle size={14} className="text-yellow-400 mt-0.5 flex-shrink-0" />
        <p className="font-mono text-[0.68rem] text-[#8494a7] leading-6">
          <strong className="text-yellow-400">Advisory Only:</strong> These results are AI-generated recommendations.
          All final legal decisions, verdicts, and orders remain exclusively within the jurisdiction of qualified human judges.
        </p>
      </div>
    </div>
  )
}
