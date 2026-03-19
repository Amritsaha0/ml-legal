// src/components/ui/AboutSection.jsx

const TEAM = [
  { initials: 'AS', name: 'Amrit Saha',                  roll: '22ECE1005', grad: 'linear-gradient(135deg,#3b9eff,#00d4ff)' },
  { initials: 'EB', name: 'Einstein Pio Barnabe Souza',   roll: '22ECE1009', grad: 'linear-gradient(135deg,#e8b84b,#f5c842)' },
  { initials: 'AG', name: 'Ahan G Suresh',                roll: '22ECE1039', grad: 'linear-gradient(135deg,#a78bfa,#7c6de8)' },
]

const GUIDES = [
  { initials: 'PP', name: 'Dr. Pragati Patel',      role: 'Project Guide' },
  { initials: 'NK', name: 'Dr. Nithin Kumar Y.B.',  role: 'Project Guide' },
]

const METRICS = [
  { label: 'Accuracy',  val: '94.0%' },
  { label: 'Precision', val: '92.0%' },
  { label: 'Recall',    val: '95.0%' },
  { label: 'F1-Score',  val: '93.0%' },
]

export default function AboutSection() {
  return (
    <section id="about" className="py-24 px-6 max-w-5xl mx-auto">

      {/* Performance */}
      <div className="mb-16">
        <p className="font-mono text-[0.7rem] tracking-[0.16em] text-accent-gold uppercase mb-2">
          04 — Performance
        </p>
        <h2 className="font-syne text-3xl md:text-4xl font-extrabold mb-8">Evaluation Metrics</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {METRICS.map(m => (
            <div
              key={m.label}
              className="bg-[#111827] border border-[#1e2d40] rounded-2xl p-5 text-center hover:-translate-y-1 transition-transform"
            >
              <div
                className="font-syne text-3xl font-extrabold bg-clip-text text-transparent mb-1"
                style={{ backgroundImage: 'linear-gradient(135deg,#3b9eff,#00d4ff)' }}
              >
                {m.val}
              </div>
              <div className="font-mono text-[0.68rem] tracking-widest text-[#8494a7] uppercase">{m.label}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Team */}
      <div className="mb-10">
        <p className="font-mono text-[0.7rem] tracking-[0.16em] text-accent-gold uppercase mb-2">
          05 — Team
        </p>
        <h2 className="font-syne text-3xl md:text-4xl font-extrabold mb-8">Built at NIT Goa</h2>

        <p className="font-mono text-[0.68rem] tracking-widest text-[#8494a7] uppercase mb-4">Student Team</p>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          {TEAM.map(t => (
            <div
              key={t.roll}
              className="flex items-center gap-4 bg-[#111827] border border-[#1e2d40] rounded-2xl p-4 hover:border-accent-blue/30 transition-colors"
            >
              <div
                className="w-12 h-12 rounded-full flex items-center justify-center font-syne font-extrabold text-[#080c12] flex-shrink-0"
                style={{ background: t.grad }}
              >
                {t.initials}
              </div>
              <div>
                <div className="font-syne font-bold text-sm text-[#f0f4ff]">{t.name}</div>
                <div className="font-mono text-[0.68rem] text-[#8494a7]">{t.roll}</div>
              </div>
            </div>
          ))}
        </div>

        <p className="font-mono text-[0.68rem] tracking-widest text-[#8494a7] uppercase mb-4">Project Guides</p>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
          {GUIDES.map(g => (
            <div
              key={g.name}
              className="flex items-center gap-4 bg-[#111827] border border-accent-gold/15 rounded-2xl p-4"
            >
              <div className="w-11 h-11 rounded-full flex items-center justify-center font-syne font-extrabold text-accent-gold bg-accent-gold/10 border border-accent-gold/20 flex-shrink-0 text-sm">
                {g.initials}
              </div>
              <div>
                <div className="font-syne font-bold text-sm text-[#f0f4ff]">{g.name}</div>
                <div className="font-mono text-[0.68rem] text-[#8494a7]">{g.role}</div>
              </div>
            </div>
          ))}
        </div>

        <div className="inline-flex items-center gap-2 px-4 py-2 bg-[#0d1420] border border-[#1e2d40] rounded-lg font-mono text-[0.7rem] text-[#8494a7]">
          📅 19th November 2025 — National Institute of Technology Goa
        </div>
      </div>
    </section>
  )
}
