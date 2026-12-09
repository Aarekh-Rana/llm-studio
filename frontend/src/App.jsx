import { useEffect, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { getHealth, getTasks } from './api'
import { TASKS } from './tasks'
import TaskCard from './components/TaskCard'
import TaskScreen from './components/TaskScreen'

function OllamaStatus({ up }) {
  if (up === null) return null
  const text = up ? 'Ollama running · all generation is local and free' : 'Ollama not reachable · start it with `ollama serve`'
  return (
    <div className={`inline-flex items-center gap-2 rounded-full px-4 py-1.5 text-sm ${up ? 'bg-emerald-100 text-emerald-800' : 'bg-rose-100 text-rose-800'}`}>
      <span className={`h-2 w-2 rounded-full ${up ? 'bg-emerald-500' : 'bg-rose-500'}`} />
      {text}
    </div>
  )
}

export default function App() {
  const [openId, setOpenId] = useState(null)
  const [modelLabels, setModelLabels] = useState({})
  const [ollamaUp, setOllamaUp] = useState(null)

  useEffect(() => {
    getTasks()
      .then((list) => setModelLabels(Object.fromEntries(list.map((t) => [t.id, t.model_label]))))
      .catch(() => console.log('backend not running yet'))
    getHealth()
      .then((health) => setOllamaUp(health.ollama))
      .catch(() => setOllamaUp(false))
  }, [])

  const openTask = TASKS.find((t) => t.id === openId)

  return (
    <div className="relative min-h-screen overflow-hidden">
      {/* soft colour blobs behind the home grid */}
      <div className="pointer-events-none absolute -left-40 -top-40 h-[28rem] w-[28rem] rounded-full bg-amber-200/50 blur-3xl" />
      <div className="pointer-events-none absolute -right-32 top-20 h-[26rem] w-[26rem] rounded-full bg-fuchsia-200/50 blur-3xl" />
      <div className="pointer-events-none absolute bottom-0 left-1/3 h-[24rem] w-[24rem] rounded-full bg-emerald-200/40 blur-3xl" />

      <main className="relative mx-auto max-w-6xl px-6 py-14">
        <motion.header initial={{ opacity: 0, y: -12 }} animate={{ opacity: 1, y: 0 }} className="mb-12 text-center">
          <h1 className="bg-gradient-to-r from-amber-500 via-fuchsia-600 to-emerald-600 bg-clip-text text-6xl font-extrabold tracking-tight text-transparent">
            LLM Studio
          </h1>
          <p className="mx-auto mt-4 max-w-xl text-lg text-stone-600">
            Six writing studios. Each one runs on the local model that won its own contest.
          </p>
          <div className="mt-5">
            <OllamaStatus up={ollamaUp} />
          </div>
        </motion.header>

        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {TASKS.map((task, i) =>
            task.id === openId ? (
              <div key={task.id} className="min-h-60" />
            ) : (
              <TaskCard key={task.id} task={task} index={i} modelLabel={modelLabels[task.id]} onOpen={() => setOpenId(task.id)} />
            ),
          )}
        </div>
      </main>

      <AnimatePresence>
        {openTask && (
          <TaskScreen key={openTask.id} task={openTask} modelLabel={modelLabels[openTask.id]} onClose={() => setOpenId(null)} />
        )}
      </AnimatePresence>
    </div>
  )
}
