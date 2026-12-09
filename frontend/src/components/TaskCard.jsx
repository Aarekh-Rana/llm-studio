import { motion } from 'framer-motion'
import { Cpu } from 'lucide-react'
import { themeStyle } from '../tasks'

export default function TaskCard({ task, index, modelLabel, onOpen }) {
  const Icon = task.icon
  const accent = task.theme.accent

  return (
    <motion.button
      layoutId={`card-${task.id}`}
      onClick={onOpen}
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0, transition: { delay: index * 0.06 } }}
      whileHover={{ y: -8, boxShadow: `0 24px 48px -16px ${accent}` }}
      whileTap={{ scale: 0.98 }}
      style={{ ...themeStyle(task.theme), background: task.theme.bg, borderRadius: 24 }}
      className="relative flex min-h-60 cursor-pointer flex-col items-start overflow-hidden p-6 text-left shadow-md ring-1 ring-black/5"
    >
      <motion.div
        animate={task.bouncy ? { y: [0, -6, 0], rotate: [0, -6, 6, 0] } : undefined}
        transition={{ repeat: Infinity, duration: 2.2, ease: 'easeInOut' }}
        className="mb-5 grid h-14 w-14 place-items-center rounded-2xl shadow-sm"
        style={{ background: 'var(--accent)', color: 'var(--accent-ink)' }}
      >
        <Icon size={28} strokeWidth={2.2} />
      </motion.div>

      <h2 className="text-2xl font-bold" style={{ fontFamily: 'var(--heading)', color: 'var(--ink)' }}>
        {task.name}
      </h2>
      <p className="mt-1 text-base" style={{ fontFamily: 'var(--body)', color: 'var(--muted)' }}>
        {task.tagline}
      </p>

      <span
        className="mt-auto inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium backdrop-blur"
        style={{ background: 'color-mix(in srgb, var(--surface) 80%, transparent)', color: 'var(--ink)' }}
      >
        <Cpu size={13} />
        Powered by {modelLabel || '…'}
      </span>
    </motion.button>
  )
}
