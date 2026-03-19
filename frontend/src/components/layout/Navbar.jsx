// src/components/layout/Navbar.jsx
import { useState, useEffect } from 'react'
import { Scale, Activity } from 'lucide-react'

const links = [
  { label: 'Analyze', href: '#analyze' },
  { label: 'Pipeline', href: '#pipeline' },
  { label: 'Cases', href: '#cases' },
  { label: 'About', href: '#about' },
]

export default function Navbar({ apiStatus }) {
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    const handler = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', handler)
    return () => window.removeEventListener('scroll', handler)
  }, [])

  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        scrolled
          ? 'bg-[#080c12]/90 backdrop-blur-xl border-b border-[#1e2d40]'
          : 'bg-transparent'
      }`}
    >
      <div className="max-w-7xl mx-auto px-6 flex items-center justify-between h-16">
        {/* Logo */}
        <a href="#" className="flex items-center gap-2 group">
          <div className="w-8 h-8 rounded-lg bg-accent-blue/10 border border-accent-blue/30 flex items-center justify-center group-hover:bg-accent-blue/20 transition-colors">
            <Scale size={14} className="text-accent-blue" />
          </div>
          <span className="font-mono text-xs tracking-widest text-[#8494a7] uppercase">
            NIT_GOA <span className="text-accent-blue">// ML-LEGAL</span>
          </span>
        </a>

        {/* Links */}
        <div className="hidden md:flex items-center gap-8">
          {links.map(l => (
            <a
              key={l.href}
              href={l.href}
              className="font-mono text-[0.72rem] tracking-widest uppercase text-[#8494a7] hover:text-accent-blue transition-colors"
            >
              {l.label}
            </a>
          ))}
        </div>

        {/* API status indicator */}
        <div className="flex items-center gap-2 font-mono text-[0.7rem]">
          <div
            className={`w-1.5 h-1.5 rounded-full ${
              apiStatus === 'healthy' ? 'bg-green-400 animate-pulse' :
              apiStatus === 'error'   ? 'bg-red-400' : 'bg-yellow-400 animate-pulse'
            }`}
          />
          <span className="text-[#8494a7] hidden sm:block">
            {apiStatus === 'healthy' ? 'API Online' :
             apiStatus === 'error'   ? 'API Offline' : 'Connecting...'}
          </span>
        </div>
      </div>
    </nav>
  )
}
