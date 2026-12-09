import { useState } from 'react'
import Markdown from 'react-markdown'
import { Check, Copy, Download, RotateCcw, Square } from 'lucide-react'

function ActionButton({ icon: Icon, label, onClick, disabled }) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className="inline-flex cursor-pointer items-center gap-1.5 rounded-full px-3.5 py-1.5 text-sm font-medium ring-1 ring-black/10 transition hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-40"
      style={{ background: 'var(--surface)', color: 'var(--ink)' }}
    >
      <Icon size={15} /> {label}
    </button>
  )
}

export default function OutputPanel({ task, text, status, error, onRegenerate, onStop }) {
  const [copied, setCopied] = useState(false)
  const streaming = status === 'streaming'
  const hasText = text.length > 0

  async function copy() {
    await navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }

  function download() {
    const extension = task.markdown ? 'md' : 'txt'
    const blob = new Blob([text], { type: 'text/plain' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = `${task.id}-${Date.now()}.${extension}`
    link.click()
    URL.revokeObjectURL(link.href)
  }

  return (
    <div className="flex min-h-[28rem] flex-col rounded-3xl p-6 shadow-sm ring-1 ring-black/5" style={{ background: 'var(--surface)' }}>
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <h2 className="mr-auto text-xl font-bold" style={{ fontFamily: 'var(--heading)' }}>Result</h2>
        {streaming ? (
          <ActionButton icon={Square} label="Stop" onClick={onStop} />
        ) : (
          <ActionButton icon={RotateCcw} label="Regenerate" onClick={onRegenerate} disabled={status === 'idle'} />
        )}
        <ActionButton icon={copied ? Check : Copy} label={copied ? 'Copied' : 'Copy'} onClick={copy} disabled={!hasText} />
        <ActionButton icon={Download} label="Download" onClick={download} disabled={!hasText || streaming} />
      </div>

      {error && <div className="mb-4 rounded-xl bg-rose-50 px-4 py-3 text-rose-700">{error}</div>}

      {!hasText && !error && (
        <div className="grid flex-1 place-items-center text-center" style={{ color: 'var(--muted)' }}>
          {streaming ? 'Thinking… (the first word can take a few seconds on a laptop)' : `Fill in the form and your ${task.name} result appears here.`}
        </div>
      )}

      {hasText && (
        <div className={`text-[1.05rem] leading-relaxed ${streaming ? 'cursor-blink' : ''}`}>
          {task.markdown ? (
            <div className="markdown"><Markdown>{text}</Markdown></div>
          ) : (
            <p className="whitespace-pre-wrap">{text}</p>
          )}
        </div>
      )}
    </div>
  )
}
