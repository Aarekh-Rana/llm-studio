import { BookOpen, Laugh, Mail, Music, Newspaper, NotebookPen } from 'lucide-react'

// Background patterns, kept as plain CSS so each task screen feels different.
const dots = 'radial-gradient(#f5c400 1.5px, transparent 1.5px) 0 0 / 22px 22px'
const waves =
  "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='40'%3E%3Cpath d='M0 20 Q30 0 60 20 T120 20' fill='none' stroke='%23e9b8f5' stroke-width='2'/%3E%3C/svg%3E\") 0 0 / 120px 40px, linear-gradient(135deg, #f6ecff, #fde7f3)"
const pages = 'repeating-linear-gradient(90deg, transparent 0 46px, rgba(139,90,43,.06) 46px 47px), #f5ebdd'
const columns = 'repeating-linear-gradient(90deg, transparent 0 220px, rgba(0,0,0,.06) 220px 221px), #fafaf7'
const notebook =
  'linear-gradient(90deg, transparent 0 56px, rgba(220,38,38,.25) 56px 58px, transparent 58px), repeating-linear-gradient(180deg, transparent 0 31px, rgba(21,128,61,.14) 31px 32px), #f0fdf4'

const select = (name, label, options) => ({
  name,
  label,
  type: 'select',
  options: options.map((o) => (typeof o === 'object' ? o : { value: o, label: o[0].toUpperCase() + o.slice(1) })),
})

export const TASKS = [
  {
    id: 'joke',
    name: 'Giggle Lab',
    tagline: 'Clean jokes, puns and one-liners on anything',
    icon: Laugh,
    theme: {
      bg: dots + ', #fff8d6', surface: '#ffffff', ink: '#3d2c00', muted: '#8a6d1d',
      accent: '#ffc107', accentInk: '#3d2c00', heading: 'Fredoka', body: 'Fredoka',
    },
    bouncy: true,
    fields: [
      { name: 'topic', label: 'What should the jokes be about?', type: 'text', placeholder: 'cats, coffee, Mondays…' },
      select('style', 'Style', ['one-liner', 'pun', 'story joke']),
    ],
  },
  {
    id: 'song',
    name: 'Melody Maker',
    tagline: 'Write a song for any mood',
    icon: Music,
    theme: {
      bg: waves, surface: 'rgba(255,255,255,.85)', ink: '#3b0764', muted: '#86198f',
      accent: '#c026d3', accentInk: '#ffffff', heading: 'Quicksand', body: 'Quicksand',
    },
    fields: [
      { name: 'topic', label: 'What is the song about?', type: 'text', placeholder: 'a road trip with old friends' },
      select('mood', 'Mood', ['happy', 'sad', 'romantic', 'motivational', 'nostalgic']),
      select('genre', 'Genre', ['pop', 'rock', 'country', 'hip-hop', 'folk', { value: 'r&b', label: 'R&B' }]),
    ],
  },
  {
    id: 'story',
    name: 'Story Forge',
    tagline: 'Short stories with a real beginning, middle and end',
    icon: BookOpen,
    theme: {
      bg: pages, surface: '#fffaf2', ink: '#3e2a16', muted: '#8b5a2b',
      accent: '#8b5a2b', accentInk: '#fffaf2', heading: 'Lora', body: 'Lora',
    },
    fields: [
      { name: 'plot', label: 'Plot idea', type: 'textarea', placeholder: 'a lighthouse keeper finds a letter from the future' },
      select('genre', 'Genre', ['fantasy', 'adventure', 'mystery', 'sci-fi', 'comedy', 'fairy tale']),
      select('length', 'Length', [
        { value: 'short', label: 'Short (~300 words)' },
        { value: 'medium', label: 'Medium (~600 words)' },
        { value: 'long', label: 'Long (~1000 words)' },
      ]),
      select('age_group', 'Age group', ['kids', 'teens', 'adults']),
    ],
  },
  {
    id: 'email',
    name: 'Inbox Pro',
    tagline: 'Professional emails and replies in the right tone',
    icon: Mail,
    theme: {
      bg: '#f4f6fb', surface: '#ffffff', ink: '#0f172a', muted: '#475569',
      accent: '#1e3a8a', accentInk: '#ffffff', heading: 'Inter', body: 'Inter',
    },
    fields: [
      { name: 'purpose', label: 'What do you need to say?', type: 'textarea', placeholder: 'ask for a 2-day extension on my report' },
      { name: 'recipient', label: 'Who is it to?', type: 'text', placeholder: 'my professor, Dr. Lee' },
      select('tone', 'Tone', ['formal', 'friendly', 'firm', 'apology']),
    ],
  },
  {
    id: 'news',
    name: 'Newsroom',
    tagline: 'Turn your notes into a news article',
    icon: Newspaper,
    theme: {
      bg: columns, surface: '#ffffff', ink: '#111111', muted: '#525252',
      accent: '#dc2626', accentInk: '#ffffff', heading: 'Playfair Display', body: 'Lora',
    },
    fields: [
      { name: 'facts', label: 'Facts or notes (one per line)', type: 'textarea', rows: 7, placeholder: '- Town council voted 7-2 to build a library\n- Cost: $4.2m…' },
      { name: 'angle', label: 'Angle (optional)', type: 'text', optional: true, placeholder: 'what it means for families' },
      select('word_count', 'Length', [
        { value: 200, label: '~200 words' },
        { value: 400, label: '~400 words' },
        { value: 600, label: '~600 words' },
      ]),
    ],
  },
  {
    id: 'study',
    name: 'Study Buddy',
    tagline: 'Notes and answers from your own documents',
    icon: NotebookPen,
    theme: {
      bg: notebook, surface: 'rgba(255,255,255,.9)', ink: '#14532d', muted: '#3f6212',
      accent: '#15803d', accentInk: '#ffffff', heading: 'Patrick Hand', body: 'Quicksand',
    },
    markdown: true,
    fields: [
      { name: 'question', label: 'What do you want to learn?', type: 'textarea', placeholder: 'Make notes on how cells move substances across the membrane' },
      select('mode', 'Output', [
        { value: 'notes', label: 'Study notes' },
        { value: 'summary', label: 'Summary' },
        { value: 'qa', label: 'Answer + practice questions' },
      ]),
    ],
  },
]

export function defaultValues(task) {
  const values = {}
  for (const field of task.fields) {
    values[field.name] = field.type === 'select' ? field.options[0].value : ''
  }
  return values
}

export function themeStyle(theme) {
  return {
    '--bg': theme.bg,
    '--surface': theme.surface,
    '--ink': theme.ink,
    '--muted': theme.muted,
    '--accent': theme.accent,
    '--accent-ink': theme.accentInk,
    '--heading': `"${theme.heading}", serif`,
    '--body': `"${theme.body}", system-ui, sans-serif`,
  }
}
