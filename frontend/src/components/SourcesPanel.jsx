import { motion } from 'framer-motion'
import { ExternalLink, FileText, Globe } from 'lucide-react'

export default function SourcesPanel({ sources }) {
  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="rounded-3xl p-6 shadow-sm ring-1 ring-black/5" style={{ background: 'var(--surface)' }}>
      <h2 className="mb-3 text-xl font-bold" style={{ fontFamily: 'var(--heading)' }}>Sources</h2>
      {sources.length === 0 && <p style={{ color: 'var(--muted)' }}>No sources found. Upload documents or turn on web search.</p>}
      <ol className="space-y-3">
        {sources.map((source, i) => (
          <li key={i} className="flex gap-3">
            <span className="grid h-7 w-7 shrink-0 place-items-center rounded-full text-sm font-bold" style={{ background: 'var(--accent)', color: 'var(--accent-ink)' }}>
              {i + 1}
            </span>
            <div className="min-w-0">
              <div className="flex items-center gap-1.5 font-semibold">
                {source.url ? <Globe size={14} /> : <FileText size={14} />}
                {source.url ? (
                  <a href={source.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 truncate underline">
                    {source.title} <ExternalLink size={12} />
                  </a>
                ) : (
                  <span className="truncate">{source.title}</span>
                )}
                {source.score != null && (
                  <span className="ml-1 text-xs font-normal" style={{ color: 'var(--muted)' }}>match {Math.round(source.score * 100)}%</span>
                )}
              </div>
              <p className="line-clamp-2 text-sm" style={{ color: 'var(--muted)' }}>{source.text}</p>
            </div>
          </li>
        ))}
      </ol>
    </motion.div>
  )
}
