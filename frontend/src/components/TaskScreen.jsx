import { useEffect, useRef, useState } from 'react'
import { motion } from 'framer-motion'
import { ArrowLeft, Cpu, Sparkles } from 'lucide-react'
import { streamEvents } from '../api'
import { defaultValues, themeStyle } from '../tasks'
import Field from './Field'
import OutputPanel from './OutputPanel'
import SourcesPanel from './SourcesPanel'
import StudyUpload from './StudyUpload'

export default function TaskScreen({ task, modelLabel, onClose }) {
  const [values, setValues] = useState(() => defaultValues(task))
  const [output, setOutput] = useState('')
  const [sources, setSources] = useState(null)
  const [status, setStatus] = useState('idle') // idle | streaming | done | error
  const [error, setError] = useState('')
  const [docSet, setDocSet] = useState(null)
  const [useWeb, setUseWeb] = useState(false)
  const [uploading, setUploading] = useState(false)
  const abortRef = useRef(null)
  const Icon = task.icon
  const isStudy = task.id === 'study'

  // Esc goes back home, and any running stream stops when the screen closes.
  useEffect(() => {
    const onKey = (e) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => {
      window.removeEventListener('keydown', onKey)
      abortRef.current?.abort()
    }
  }, [onClose])

  const missingInput = task.fields.some((f) => f.type !== 'select' && !f.optional && !String(values[f.name]).trim())

  async function generate() {
    abortRef.current?.abort()
    const controller = new AbortController()
    abortRef.current = controller
    setOutput('')
    setSources(null)
    setError('')
    setStatus('streaming')

    const url = isStudy ? '/api/study/ask' : `/api/generate/${task.id}`
    const body = isStudy ? { ...values, set_id: docSet?.set_id ?? null, use_web: useWeb } : values
    try {
      await streamEvents(url, body, (event) => {
        if (event.type === 'token') setOutput((text) => text + event.text)
        if (event.type === 'sources') setSources(event.sources)
        if (event.type === 'error') throw new Error(event.message)
      }, controller.signal)
      setStatus('done')
    } catch (e) {
      if (e.name === 'AbortError') {
        setStatus('done')
        return
      }
      setError(e.message)
      setStatus('error')
    }
  }

  return (
    <motion.div
      layoutId={`card-${task.id}`}
      style={{ ...themeStyle(task.theme), background: task.theme.bg, borderRadius: 0 }}
      className="fixed inset-0 z-20 overflow-y-auto"
    >
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0, transition: { delay: 0.15 } }}
        exit={{ opacity: 0 }}
        className="mx-auto max-w-6xl px-6 py-8"
        style={{ fontFamily: 'var(--body)', color: 'var(--ink)' }}
      >
        <header className="mb-8 flex flex-wrap items-center gap-4">
          <button onClick={onClose} className="grid h-11 w-11 cursor-pointer place-items-center rounded-full shadow-sm transition hover:scale-105" style={{ background: 'var(--surface)' }} aria-label="Back to all studios">
            <ArrowLeft size={20} />
          </button>
          <div className="grid h-12 w-12 place-items-center rounded-2xl" style={{ background: 'var(--accent)', color: 'var(--accent-ink)' }}>
            <Icon size={26} />
          </div>
          <div>
            <h1 className="text-3xl font-bold leading-tight" style={{ fontFamily: 'var(--heading)' }}>{task.name}</h1>
            <p style={{ color: 'var(--muted)' }}>{task.tagline}</p>
          </div>
          <span className="ml-auto inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-sm" style={{ background: 'var(--surface)' }}>
            <Cpu size={14} /> Powered by {modelLabel || '…'}
          </span>
        </header>

        <div className="grid gap-6 lg:grid-cols-[380px_1fr]">
          <section className="space-y-4 self-start rounded-3xl p-6 shadow-sm ring-1 ring-black/5" style={{ background: 'var(--surface)' }}>
            {isStudy && (
              <StudyUpload docSet={docSet} onUploaded={setDocSet} onClear={() => setDocSet(null)} useWeb={useWeb} onToggleWeb={setUseWeb} uploading={uploading} setUploading={setUploading} />
            )}
            {task.fields.map((field) => (
              <Field key={field.name} field={field} value={values[field.name]} onChange={(value) => setValues((v) => ({ ...v, [field.name]: value }))} />
            ))}
            <button
              onClick={generate}
              disabled={missingInput || uploading || status === 'streaming'}
              className="flex w-full cursor-pointer items-center justify-center gap-2 rounded-2xl py-3.5 text-lg font-semibold shadow transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-50"
              style={{ background: 'var(--accent)', color: 'var(--accent-ink)', fontFamily: 'var(--heading)' }}
            >
              <Sparkles size={20} />
              {status === 'streaming' ? 'Writing…' : 'Write it'}
            </button>
          </section>

          <section className="space-y-4">
            <OutputPanel
              task={task}
              text={output}
              status={status}
              error={error}
              onRegenerate={generate}
              onStop={() => abortRef.current?.abort()}
            />
            {sources && <SourcesPanel sources={sources} />}
          </section>
        </div>
      </motion.div>
    </motion.div>
  )
}
