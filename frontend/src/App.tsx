
import { useEffect, useState } from 'react'
import './App.css'

interface HealthResponse {
  status: string
}

function App() {
  const [health, setHealth] = useState<string>('Checking...')
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    async function checkBackend() {
      try {
        const response = await fetch(
          'http://127.0.0.1:8000/health'
        )

        if (!response.ok) {
          throw new Error('Backend request failed')
        }

        const data: HealthResponse = await response.json()

        setHealth(data.status)
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : 'Something went wrong'
        )
      }
    }

    checkBackend()
  }, [])

  return (
    <main>
      <h1>NECHO</h1>
      <h2>Backend Connection Test</h2>

      <p>Backend status: {health}</p>

      {error && <p>Error: {error}</p>}
    </main>
  )
}

export default App
