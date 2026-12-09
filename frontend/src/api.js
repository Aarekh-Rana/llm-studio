export async function getTasks() {
  const response = await fetch('/api/tasks')
  if (!response.ok) throw new Error('backend not reachable')
  return response.json()
}

export async function getHealth() {
  const response = await fetch('/api/health')
  if (!response.ok) throw new Error('backend not reachable')
  return response.json()
}

function errorMessage(body, status) {
  if (typeof body?.detail === 'string') return body.detail
  if (Array.isArray(body?.detail)) {
    // FastAPI validation errors: [{loc: [..., 'topic'], msg: '...'}]
    return body.detail.map((e) => `${e.loc?.at(-1)}: ${e.msg}`).join(', ')
  }
  return `Request failed (${status})`
}

/** POST a request and read server-sent events until the stream ends. */
export async function streamEvents(url, body, onEvent, signal) {
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
    signal,
  })
  if (!response.ok) {
    const errorBody = await response.json().catch(() => null)
    throw new Error(errorMessage(errorBody, response.status))
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    // Events are separated by a blank line. Keep any half-received event in the buffer.
    const events = buffer.split('\n\n')
    buffer = events.pop()
    for (const event of events) {
      if (event.startsWith('data: ')) onEvent(JSON.parse(event.slice(6)))
    }
  }
}

export async function uploadFiles(files) {
  const form = new FormData()
  for (const file of files) form.append('files', file)
  const response = await fetch('/api/study/upload', { method: 'POST', body: form })
  const body = await response.json().catch(() => null)
  if (!response.ok) throw new Error(errorMessage(body, response.status))
  return body
}
