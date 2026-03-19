// src/components/pipeline/PipelineSection.jsx

const PHASES = [
  {
    n: '01',
    title: 'Summarizer',
    model: 'facebook/bart-large-cnn',
    color: 'border-accent-blue/30 hover:border-accent-blue/60',
    badge: 'bg-accent-blue/10 text-accent-blue border-accent-blue/30',
    desc:
      'Ingests raw FIR text and condenses it using the BART transformer. Removes noise and focuses downstream models on core incident facts.',
    icon: '📝',
  },
  {
    n: '02',
    title: 'Crime Classifier',
    model: 'BERT fine-tuned on 10K cases',
    color: 'border-cyan-500/30 hover:border-cyan-500/60',
    badge: 'bg-cyan-500/10 text-cyan-400 border-cyan-500/30',
    desc:
      'Fine-tuned BERT assigns the summarized text to one of 5 categories (Theft, Assault, Cybercrime, Fraud, Burglary) via softmax probabilities.',
    icon: '🏷️',
  },
  {
    n: '03',
    title: 'Case Retriever',
    model: 'all-MiniLM-L6-v2 + FAISS',
    color: 'border-purple-500/30 hover:border-purple-500/60',
    badge: 'bg-purple-500/10 text-purple-400 border-purple-500/30',
    desc:
      'Encodes the summary into a 384-dim embedding and searches a FAISS index with cosine similarity to retrieve the most relevant past verdicts.',
    icon: '🔍',
  },
  {
    n: '04',
    title: 'Priority Assigner',
    model: 'Decision Tree Classifier',
    color: 'border-yellow-500/30 hover:border-yellow-500/60',
    badge: 'bg-yellow-500/10 text-yellow-400 border-yellow-500/30',
    desc:
      'Uses case age, crime severity, and human-rights flags as features. A trained Decision Tree outputs HIGH / MEDIUM / LOW urgency with interpretable rules.',
    icon: '⚡',
  },
  {
    n: '05',
    title: 'IPC Predictor',
    model: 'BERT + Multi-Label Sigmoid Head',
    color: 'border-red-500/30 hover:border-red-500/60',
    badge: 'bg-red-500/10 text-red-400 border-red-500/30',
    desc:
      'A BERT model with a sigmoid output layer independently scores each IPC section, returning a ranked list of applicable Indian Penal Code sections.',
    icon: '⚖️',
  },
]

export default function PipelineSection() {
  return (
    <section id="pipeline" className="py-24 px-6 max-w-5xl mx-auto">
      <div className="mb-12">
        <p className="font-mono text-[0.7rem] tracking-[0.16em] text-accent-blue uppercase mb-2">
          03 — Architecture
        </p>
        <h2 className="font-syne text-3xl md:text-4xl font-extrabold mb-3">
          The 5-Phase ML Pipeline
        </h2>
        <p className="text-[#8494a7] max-w-lg">
          A modular, end-to-end system that transforms raw FIR text into structured legal intelligence.
        </p>
      </div>

      {/* Vertical timeline */}
      <div className="relative">
        {/* Connector line */}
        <div
          className="absolute left-5 top-5 bottom-5 w-px hidden md:block"
          style={{ background: 'linear-gradient(to bottom, #3b9eff, transparent)' }}
        />

        <div className="space-y-4">
          {PHASES.map((p, i) => (
            <div
              key={p.n}
              className={`relative flex gap-6 p-5 rounded-2xl bg-[#111827] border transition-all duration-300 ${p.color} group`}
            >
              {/* Phase number */}
              <div className="flex-shrink-0 w-10 h-10 rounded-full bg-[#080c12] border border-[#1e2d40] group-hover:border-current flex items-center justify-center font-mono text-xs text-[#8494a7] group-hover:text-inherit transition-colors z-10">
                {p.n}
              </div>

              <div className="flex-1 min-w-0">
                <div className="flex flex-wrap items-center gap-2 mb-1.5">
                  <span className="font-syne font-bold text-[#f0f4ff]">{p.title}</span>
                  <span className={`font-mono text-[0.65rem] px-2 py-0.5 rounded-full border ${p.badge}`}>
                    {p.model}
                  </span>
                </div>
                <p className="text-[#8494a7] text-sm leading-7">{p.desc}</p>
              </div>

              <span className="text-2xl flex-shrink-0 self-center">{p.icon}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
