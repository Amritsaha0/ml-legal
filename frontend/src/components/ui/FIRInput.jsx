// src/components/ui/FIRInput.jsx
import { useState } from 'react'
import { Send, RotateCcw, AlertCircle, Sliders } from 'lucide-react'

const EXAMPLES = [
  "Thieves broke the balcony door of my house at night and stole cash worth Rs. 50,000 and gold jewelry.",
  "The accused Raju beat the complainant with an iron rod near the bus stop resulting in a fracture.",
  "Complainant received a phone call from an unknown person posing as a bank official. After sharing OTP, Rs. 25,000 was debited from the account.",
  "Accused presented forged property documents and cheated the complainant of Rs. 2 lakhs under the pretext of selling a plot.",
  "Unknown persons hacked into the complainant's Facebook account and sent fraudulent messages to contacts.",
]

export default function FIRInput({ onAnalyze, loading, onReset, hasResult }) {
  const [text, setText]         = useState('')
  const [severity, setSeverity] = useState(5)
  const [showOpts, setShowOpts] = useState(false)

  const handleSubmit = () => {
    if (text.trim().length < 20) return
    onAnalyze(text.trim(), severity)
  }

  const loadExample = (ex) => {
    setText(ex)
  }

  return (
    <section id="analyze" className="py-24 px-6 max-w-5xl mx-auto">
      {/* Section header */}
      <div className="mb-10">
        <p className="font-mono text-[0.7rem] tracking-[0.16em] text-accent-blue uppercase mb-2">01 — Input</p>
        <h2 className="font-syne text-3xl md:text-4xl font-extrabold mb-3">Analyze a FIR</h2>
        <p className="text-[#8494a7] max-w-lg">
          Paste raw First Information Report (FIR) text below. The system will run it through the full 5-phase ML pipeline.
        </p>
      </div>

      <div className="bg-[#111827] border border-[#1e2d40] rounded-2xl overflow-hidden">
        {/* Terminal bar */}
        <div className="flex items-center gap-2 px-4 py-3 bg-[#0d1420] border-b border-[#1e2d40]">
          <div className="w-2.5 h-2.5 rounded-full bg-[#ff5f57]" />
          <div className="w-2.5 h-2.5 rounded-full bg-[#febc2e]" />
          <div className="w-2.5 h-2.5 rounded-full bg-[#28c840]" />
          <span className="font-mono text-[0.65rem] text-[#8494a7] ml-2">fir_input.txt</span>
        </div>

        {/* Textarea */}
        <div className="p-5">
          <textarea
            value={text}
            onChange={e => setText(e.target.value)}
            placeholder="Enter raw FIR / case description text here...&#10;&#10;Example: Thieves broke the balcony door of my house at night and stole cash..."
            rows={7}
            className="w-full bg-transparent text-[#f0f4ff] font-mono text-sm leading-7 resize-none outline-none placeholder-[#3a4a5a]"
          />
        </div>

        {/* Options bar */}
        <div className="px-5 pb-4">
          {/* Quick examples */}
          <div className="mb-4">
            <p className="font-mono text-[0.65rem] text-[#8494a7] uppercase tracking-widest mb-2">Quick Examples</p>
            <div className="flex flex-wrap gap-2">
              {['Burglary', 'Assault', 'Cybercrime', 'Fraud', 'Hacking'].map((label, i) => (
                <button
                  key={label}
                  onClick={() => loadExample(EXAMPLES[i])}
                  className="font-mono text-[0.68rem] px-3 py-1 rounded-full border border-[#1e2d40] text-[#8494a7] hover:border-accent-blue/40 hover:text-accent-blue transition-all"
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          {/* Advanced options toggle */}
          <button
            onClick={() => setShowOpts(o => !o)}
            className="flex items-center gap-1.5 font-mono text-[0.68rem] text-[#8494a7] hover:text-accent-blue transition-colors mb-3"
          >
            <Sliders size={11} />
            Advanced Options
          </button>

          {showOpts && (
            <div className="mb-4 p-4 bg-[#0d1420] rounded-xl border border-[#1e2d40]">
              <label className="block font-mono text-[0.68rem] text-[#8494a7] uppercase tracking-widest mb-2">
                Severity Hint — {severity}/10
              </label>
              <input
                type="range"
                min={1}
                max={10}
                value={severity}
                onChange={e => setSeverity(Number(e.target.value))}
                className="w-full accent-accent-blue"
              />
              <p className="font-mono text-[0.62rem] text-[#8494a7] mt-1">
                Helps Priority Assigner when model is not yet trained.
              </p>
            </div>
          )}

          {/* Actions */}
          <div className="flex items-center justify-between gap-3">
            <span className="font-mono text-[0.65rem] text-[#8494a7]">
              {text.length}/5000 chars
            </span>
            <div className="flex gap-2">
              {hasResult && (
                <button
                  onClick={() => { setText(''); onReset() }}
                  className="flex items-center gap-1.5 px-4 py-2 rounded-lg border border-[#1e2d40] text-[#8494a7] font-syne font-semibold text-xs hover:border-[#8494a7] transition-all"
                >
                  <RotateCcw size={12} />
                  Reset
                </button>
              )}
              <button
                onClick={handleSubmit}
                disabled={loading || text.trim().length < 20}
                className="flex items-center gap-2 px-6 py-2.5 rounded-lg bg-accent-blue text-[#080c12] font-syne font-bold text-sm tracking-wide transition-all hover:-translate-y-0.5 disabled:opacity-40 disabled:cursor-not-allowed disabled:translate-y-0"
                style={{ boxShadow: '0 0 16px rgba(59,158,255,0.25)' }}
              >
                {loading ? (
                  <>
                    <div className="w-3.5 h-3.5 border-2 border-[#080c12]/30 border-t-[#080c12] rounded-full animate-spin" />
                    Processing...
                  </>
                ) : (
                  <>
                    <Send size={13} />
                    Analyze
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Character warning */}
      {text.trim().length > 0 && text.trim().length < 20 && (
        <div className="mt-3 flex items-center gap-2 text-yellow-400 font-mono text-xs">
          <AlertCircle size={12} />
          Please enter at least 20 characters.
        </div>
      )}
    </section>
  )
}
