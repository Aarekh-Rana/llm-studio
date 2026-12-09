import { useRef, useState } from 'react'
import { FileText, Globe, Loader2, UploadCloud, X } from 'lucide-react'
import { uploadFiles } from '../api'

export default function StudyUpload({ docSet, onUploaded, onClear, useWeb, onToggleWeb, uploading, setUploading }) {
  const [dragging, setDragging] = useState(false)
  const [error, setError] = useState('')
  const inputRef = useRef(null)

  async function handleFiles(fileList) {
    const files = Array.from(fileList)
    if (!files.length) return
    setUploading(true)
    setError('')
    try {
      onUploaded(await uploadFiles(files))
    } catch (e) {
      setError(e.message)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="space-y-3">
      {docSet ? (
        <div className="rounded-2xl p-4 ring-2" style={{ '--tw-ring-color': 'var(--accent)' }}>
          <div className="mb-2 flex items-center justify-between text-sm font-semibold" style={{ color: 'var(--muted)' }}>
            Your documents · {docSet.chunks} chunks indexed
            <button onClick={onClear} className="cursor-pointer rounded-full p-1 hover:bg-black/5" aria-label="Remove documents"><X size={16} /></button>
          </div>
          {docSet.files.map((name) => (
            <div key={name} className="flex items-center gap-2 truncate text-sm"><FileText size={15} /> {name}</div>
          ))}
        </div>
      ) : (
        <div
          onClick={() => inputRef.current.click()}
          onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => { e.preventDefault(); setDragging(false); handleFiles(e.dataTransfer.files) }}
          className="flex cursor-pointer flex-col items-center gap-2 rounded-2xl border-2 border-dashed p-6 text-center transition"
          style={{ borderColor: 'var(--accent)', background: dragging ? 'color-mix(in srgb, var(--accent) 10%, transparent)' : 'transparent' }}
        >
          {uploading ? <Loader2 className="animate-spin" /> : <UploadCloud size={30} style={{ color: 'var(--accent)' }} />}
          <span className="font-semibold">{uploading ? 'Reading and indexing…' : 'Drop PDF, Word or text files'}</span>
          <span className="text-xs" style={{ color: 'var(--muted)' }}>or click to choose · optional if you use web search</span>
          <input ref={inputRef} type="file" multiple accept=".pdf,.docx,.txt,.md" hidden onChange={(e) => handleFiles(e.target.files)} />
        </div>
      )}

      {error && <div className="rounded-xl bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</div>}

      <label className="flex cursor-pointer items-center justify-between rounded-2xl px-1 py-1">
        <span className="flex items-center gap-2 text-sm font-semibold" style={{ color: 'var(--muted)' }}>
          <Globe size={16} /> Also search the web
        </span>
        <button
          type="button"
          role="switch"
          aria-checked={useWeb}
          onClick={() => onToggleWeb(!useWeb)}
          className="relative h-7 w-12 cursor-pointer rounded-full transition"
          style={{ background: useWeb ? 'var(--accent)' : '#d6d3d1' }}
        >
          <span className={`absolute top-1 h-5 w-5 rounded-full bg-white shadow transition-all ${useWeb ? 'left-6' : 'left-1'}`} />
        </button>
      </label>
    </div>
  )
}
