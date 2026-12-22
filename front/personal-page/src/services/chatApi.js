const TIMEOUT_MS = 45_000

/** Sends one question to the n8n workflow and returns the answer as text. */
export async function askTwin(question, sessionId, { url = import.meta.env.VITE_CHAT_URL } = {}) {
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', SessionID: sessionId },
    body: JSON.stringify({ chatInput: question }),
    signal: AbortSignal.timeout(TIMEOUT_MS)
  })
  if (!response.ok) throw new Error(`Chat answered with status ${response.status}`)

  const answer = readAnswer(await response.text())
  if (!answer) throw new Error('Chat sent an empty answer')
  return answer
}

// n8n sends [{ output }] or { output }, depending on the "Respond" setting.
function readAnswer(body) {
  let data
  try {
    data = JSON.parse(body)
  } catch {
    return body.trim()
  }
  const output = (Array.isArray(data) ? data[0] : data)?.output
  return typeof output === 'string' ? output.trim() : ''
}
