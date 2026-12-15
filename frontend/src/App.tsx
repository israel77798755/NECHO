
import { useState, type FormEvent } from 'react'
import './App.css'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

interface UserResponse {
  id: number
  email: string
  is_active: boolean
}

interface TokenResponse {
  access_token: string
  token_type: string
}

interface ChatResponse {
  conversation_id: string
  reply: string
}

interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

type AuthMode = 'login' | 'register'

function App() {
  const [mode, setMode] = useState<AuthMode>('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  const [accessToken, setAccessToken] = useState<string | null>(null)
  const [user, setUser] = useState<UserResponse | null>(null)

  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const [chatInput, setChatInput] = useState('')
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([])
  const [conversationId, setConversationId] = useState<string | null>(null)
  const [isSending, setIsSending] = useState(false)
  const [chatError, setChatError] = useState('')

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    setMessage('')
    setError('')
    setIsSubmitting(true)

    try {
      if (mode === 'register') {
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ email, password }),
        })

        if (!response.ok) {
          const data = await response.json().catch(() => null)
          throw new Error(
            data?.detail || data?.error || 'Registration failed'
          )
        }

        setMode('login')
        setPassword('')
        setMessage('Account created successfully. Please log in.')
        return
      }

      const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      })

      if (!response.ok) {
        const data = await response.json().catch(() => null)
        throw new Error(
          data?.detail || data?.error || 'Login failed'
        )
      }

      const tokenData: TokenResponse = await response.json()

      const accountResponse = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: {
          Authorization: `Bearer ${tokenData.access_token}`,
        },
      })

      if (!accountResponse.ok) {
        throw new Error('Could not retrieve your account information')
      }

      const account: UserResponse = await accountResponse.json()

      setAccessToken(tokenData.access_token)
      setUser(account)
      setMessage('')
      setPassword('')
      setError('')
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Something went wrong'
      )
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleSendMessage(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    const question = chatInput.trim()

    if (!question || !accessToken || isSending) {
      return
    }

    setChatError('')
    setChatInput('')
    setIsSending(true)

    setChatMessages((previous) => [
      ...previous,
      { role: 'user', content: question },
    ])

    try {
      const requestBody = {
        message: question,
        ...(conversationId ? { conversation_id: conversationId } : {}),
      }

      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${accessToken}`,
        },
        body: JSON.stringify(requestBody),
      })

      if (!response.ok) {
        const data = await response.json().catch(() => null)
        throw new Error(
          data?.detail || data?.error || 'Could not get an AI response'
        )
      }

      const data: ChatResponse = await response.json()

      setConversationId(data.conversation_id)

      setChatMessages((previous) => [
        ...previous,
        { role: 'assistant', content: data.reply },
      ])
    } catch (err) {
      setChatError(
        err instanceof Error ? err.message : 'Something went wrong'
      )
    } finally {
      setIsSending(false)
    }
  }

  function handleLogout() {
    setAccessToken(null)
    setUser(null)
    setEmail('')
    setPassword('')
    setChatInput('')
    setChatMessages([])
    setConversationId(null)
    setMessage('You have logged out.')
    setError('')
    setChatError('')
  }

  if (accessToken && user) {
    return (
      <main className="chat-layout">
        <header className="chat-header">
          <div>
            <h1>NECHO</h1>
            <p>Your AI career mentor</p>
          </div>

          <div className="account-info">
            <span>{user.email}</span>
            <button className="logout-button" onClick={handleLogout}>
              Log out
            </button>
          </div>
        </header>

        <section className="chat-container">
          <div className="chat-heading">
            <h2>AI Career Assistant</h2>
            <p>
              Ask questions about technology careers, learning roadmaps,
              skills, and projects.
            </p>
          </div>

          <div className="chat-messages">
            {chatMessages.length === 0 && (
              <div className="welcome-message">
                <h3>Welcome to NECHO!</h3>
                <p>
                  I'm here to help you understand technology careers
                  and plan your learning journey.
                </p>
                <p>What career goal would you like to work toward?</p>
              </div>
            )}

            {chatMessages.map((chatMessage, index) => (
              <div
                key={index}
                className={`message ${chatMessage.role}`}
              >
                <span className="message-label">
                  {chatMessage.role === 'user' ? 'You' : 'NECHO AI'}
                </span>
                <p>{chatMessage.content}</p>
              </div>
            ))}

            {isSending && (
              <div className="message assistant">
                <span className="message-label">NECHO AI</span>
                <p>Thinking...</p>
              </div>
            )}
          </div>

          {chatError && (
            <p className="error-message">{chatError}</p>
          )}

          <form className="chat-form" onSubmit={handleSendMessage}>
            <input
              type="text"
              value={chatInput}
              onChange={(event) => setChatInput(event.target.value)}
              placeholder="Ask NECHO about your career..."
              maxLength={4000}
              disabled={isSending}
              required
            />

            <button type="submit" disabled={isSending || !chatInput.trim()}>
              {isSending ? 'Sending...' : 'Send'}
            </button>
          </form>

          <p className="chat-footer">
            NECHO AI can make mistakes. Review important information.
          </p>
        </section>
      </main>
    )
  }

  return (
    <main className="auth-container">
      <section className="auth-card">
        <h1>NECHO</h1>
        <p className="subtitle">
          Your AI-powered career guidance platform
        </p>

        <h2>{mode === 'login' ? 'Welcome Back' : 'Create Your Account'}</h2>

        <form onSubmit={handleSubmit}>
          <label htmlFor="email">Email address</label>
          <input
            id="email"
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="Enter your email"
            required
          />

          <label htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            placeholder="Enter your password"
            minLength={8}
            maxLength={128}
            required
          />

          <button type="submit" disabled={isSubmitting}>
            {isSubmitting
              ? 'Please wait...'
              : mode === 'login'
                ? 'Log In'
                : 'Create Account'}
          </button>
        </form>

        {message && <p className="success-message">{message}</p>}
        {error && <p className="error-message">{error}</p>}

        <p className="switch-mode">
          {mode === 'login'
            ? "Don't have an account?"
            : 'Already have an account?'}
          {' '}
          <button
            type="button"
            className="text-button"
            onClick={() => {
              setMode(mode === 'login' ? 'register' : 'login')
              setMessage('')
              setError('')
            }}
          >
            {mode === 'login' ? 'Register' : 'Log in'}
          </button>
        </p>
      </section>
    </main>
  )
}

export default App
