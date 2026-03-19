// src/components/pipeline/PhaseProgress.jsx
// Shown while analysis is running — animates phase by phase

const PHASES = [
  { n: 1, name: 'Summarizer',       model: 'BART',             icon: '📝' },
  { n: 2, name: 'Classifier',       model: 'BERT Fine-tuned',  icon: '🏷️' },
  { n: 3, name: 'Case Retriever',   model: 'SentenceTransformer', icon: '🔍' },
  { n: 4, name: 'Priority Assigner',model: 'Decision Tree',    icon: '⚡' },
  { n: 5, name: 'IPC Predictor',    model: 'BERT Multi-Label', icon: '⚖️' },
]

export default function PhaseProgress({ currentPhase }) {
  return (
    <div className="max-w-5xl mx-auto px-6 pb-16">
      <div className="bg-[#111827] border border-[#1e2d40] rounded-2xl p-6">
        <p className="font-mono text-[0.7rem] tracking-widest text-accent-blue uppercase mb-6">
          Pipeline Running...
        </p>
        <div className="space-y-3">
          {PHASES.map(p => {
            const done    = currentPhase > p.n
            const active  = currentPhase === p.n
            const pending = currentPhase < p.n
            return (
              <div
                key={p.n}
                className={`flex items-center gap-4 p-3 rounded-xl transition-all duration-500 ${
                  active  ? 'bg-accent-blue/10 border border-accent-blue/30' :
                  done    ? 'bg-[#0d1420] border border-green-500/20' :
                            'opacity-30'
                }`}
              >
                {/* Status icon */}
                <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 font-mono text-xs border transition-all ${
                  done   ? 'bg-green-500/20 border-green-500/40 text-green-400' :
                  active ? 'bg-accent-blue/20 border-accent-blue/40 text-accent-blue animate-pulse' :
                           'bg-[#0d1420] border-[#1e2d40] text-[#8494a7]'
                }`}>
                  {done ? '✓' : p.n}
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-syne font-bold text-sm text-[#f0f4ff]">{p.name}</span>
                    {active && (
                      <span className="font-mono text-[0.6rem] px-2 py-0.5 rounded-full bg-accent-blue/20 text-accent-blue animate-pulse">
                        Processing
                      </span>
                    )}
                    {done && (
                      <span className="font-mono text-[0.6rem] px-2 py-0.5 rounded-full bg-green-500/10 text-green-400">
                        Done
                      </span>
                    )}
                  </div>
                  <p className="font-mono text-[0.65rem] text-[#8494a7] truncate">{p.model}</p>
                </div>

                <span className="text-xl">{p.icon}</span>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
