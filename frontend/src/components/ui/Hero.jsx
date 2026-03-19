// src/components/ui/Hero.jsx
import { ArrowDown, Scale } from 'lucide-react'

export default function Hero() {
  return (
    <section className="relative min-h-screen flex items-center justify-center overflow-hidden pt-16">

      {/* Animated grid background */}
      <div
        className="absolute inset-0 opacity-30"
        style={{
          backgroundImage: 'linear-gradient(#1e2d40 1px, transparent 1px), linear-gradient(90deg, #1e2d40 1px, transparent 1px)',
          backgroundSize: '48px 48px',
        }}
      />
      {/* Radial fade over grid */}
      <div
        className="absolute inset-0"
        style={{ background: 'radial-gradient(ellipse 80% 60% at 50% 0%, transparent 30%, #080c12 85%)' }}
      />

      {/* Glow orbs */}
      <div className="absolute top-0 left-0 w-96 h-96 rounded-full opacity-20 blur-[100px] bg-accent-blue pointer-events-none" />
      <div className="absolute bottom-20 right-0 w-72 h-72 rounded-full opacity-10 blur-[100px] bg-accent-gold pointer-events-none" />

      {/* Decorative animated ring (top-right) */}
      <div className="absolute right-[8%] top-1/2 -translate-y-1/2 opacity-[0.06] pointer-events-none hidden lg:block">
        <svg width="340" height="340" viewBox="0 0 340 340" fill="none" className="animate-spin-slow">
          <circle cx="170" cy="170" r="165" stroke="#3b9eff" strokeWidth="1.5" strokeDasharray="8 6" />
          <circle cx="170" cy="170" r="120" stroke="#3b9eff" strokeWidth="1" />
          <circle cx="170" cy="170" r="75"  stroke="#e8b84b" strokeWidth="1" strokeDasharray="4 10" />
          <circle cx="170" cy="170" r="35"  stroke="#e8b84b" strokeWidth="1.5" />
          <line x1="5" y1="170" x2="335" y2="170" stroke="#3b9eff" strokeWidth="0.5" opacity="0.5" />
          <line x1="170" y1="5" x2="170" y2="335" stroke="#3b9eff" strokeWidth="0.5" opacity="0.5" />
        </svg>
      </div>

      {/* Content */}
      <div className="relative z-10 text-center max-w-3xl mx-auto px-6">
        {/* Institution badge */}
        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-accent-blue/5 border border-accent-blue/20 mb-8">
          <Scale size={12} className="text-accent-blue" />
          <span className="font-mono text-[0.7rem] tracking-[0.14em] text-accent-blue uppercase">
            National Institute of Technology Goa
          </span>
        </div>

        <h1 className="font-syne text-4xl md:text-6xl font-extrabold leading-tight tracking-tight mb-5">
          ML Legal Decision<br />
          <span
            className="bg-clip-text text-transparent"
            style={{ backgroundImage: 'linear-gradient(135deg, #3b9eff, #00d4ff)' }}
          >
            Support System
          </span>
          <br />
          <span className="text-[#f0f4ff]">for Indian Court Cases</span>
        </h1>

        <p className="text-[#8494a7] text-lg leading-relaxed max-w-xl mx-auto mb-10">
          A <strong className="text-[#f0f4ff] font-medium">5-Phase ML Pipeline</strong> that transforms raw FIR text
          into crime classification, IPC section predictions, case priority, and similar case retrieval — in under 2 seconds.
        </p>

        <div className="flex flex-wrap gap-4 justify-center">
          <a
            href="#analyze"
            className="inline-flex items-center gap-2 px-7 py-3 rounded-lg bg-accent-blue text-[#080c12] font-syne font-bold text-sm tracking-wide transition-all hover:-translate-y-0.5 hover:shadow-[0_0_30px_rgba(59,158,255,0.4)]"
            style={{ boxShadow: '0 0 20px rgba(59,158,255,0.25)' }}
          >
            Analyze a Case
            <ArrowDown size={14} />
          </a>
          <a
            href="#pipeline"
            className="inline-flex items-center gap-2 px-7 py-3 rounded-lg border border-accent-blue/40 text-accent-blue font-syne font-semibold text-sm tracking-wide hover:bg-accent-blue/10 transition-all hover:-translate-y-0.5"
          >
            View Pipeline
          </a>
        </div>

        {/* Stats strip */}
        <div className="mt-16 grid grid-cols-3 gap-6 border-t border-[#1e2d40] pt-8">
          {[
            { val: '94%',  label: 'Accuracy' },
            { val: '5',    label: 'ML Phases' },
            { val: '10K',  label: 'Training Cases' },
          ].map(({ val, label }) => (
            <div key={label} className="text-center">
              <div
                className="font-syne text-2xl font-extrabold bg-clip-text text-transparent"
                style={{ backgroundImage: 'linear-gradient(135deg, #3b9eff, #00d4ff)' }}
              >
                {val}
              </div>
              <div className="font-mono text-[0.68rem] tracking-widest text-[#8494a7] uppercase mt-1">{label}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Scroll cue */}
      <div className="absolute bottom-8 left-1/2 -translate-x-1/2 flex flex-col items-center gap-1 opacity-30">
        <span className="font-mono text-[0.6rem] tracking-widest text-[#8494a7] uppercase">Scroll</span>
        <div className="w-px h-8 bg-gradient-to-b from-[#8494a7] to-transparent" />
      </div>
    </section>
  )
}
