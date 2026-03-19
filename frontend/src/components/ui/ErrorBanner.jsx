// src/components/ui/ErrorBanner.jsx
import { AlertCircle, RefreshCw } from 'lucide-react'

export default function ErrorBanner({ message, onRetry }) {
  return (
    <div className="max-w-5xl mx-auto px-6 pb-10">
      <div className="flex items-start gap-3 p-5 rounded-2xl bg-red-500/5 border border-red-500/20">
        <AlertCircle size={16} className="text-red-400 flex-shrink-0 mt-0.5" />
        <div className="flex-1">
          <p className="font-syne font-bold text-sm text-red-400 mb-1">Pipeline Error</p>
          <p className="font-mono text-xs text-[#8494a7] leading-6">{message}</p>
          {message?.includes('Failed to fetch') && (
            <p className="font-mono text-[0.68rem] text-[#8494a7] mt-2">
              💡 Make sure the backend is running:{' '}
              <code className="px-1.5 py-0.5 bg-[#0d1420] rounded text-accent-blue">
                uvicorn main:app --reload --port 8000
              </code>
            </p>
          )}
        </div>
        {onRetry && (
          <button
            onClick={onRetry}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-red-500/30 text-red-400 font-mono text-xs hover:bg-red-500/10 transition-colors flex-shrink-0"
          >
            <RefreshCw size={11} />
            Retry
          </button>
        )}
      </div>
    </div>
  )
}
