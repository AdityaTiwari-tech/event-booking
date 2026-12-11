import { useState } from 'react'
import { api } from './api'

const input = 'w-full rounded-lg bg-slate-800 p-3 outline-none focus:ring-2 focus:ring-indigo-500'

export default function AuthPage({ onLogin }) {
  const [isRegister, setIsRegister] = useState(false)
  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  async function submit(e) {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      if (isRegister) await api('/auth/register', { method: 'POST', body: form })
      onLogin(await api('/auth/login', { method: 'POST', body: form }))
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <main className="min-h-screen grid place-items-center bg-slate-950 p-4 text-white">
      <form onSubmit={submit} className="w-full max-w-sm space-y-4 rounded-2xl bg-slate-900 p-6">
        <h1 className="text-2xl font-bold">{isRegister ? 'Create account' : 'Log in'}</h1>
        <input className={input} name="email" type="email" placeholder="Email"
               value={form.email} onChange={change} required />
        <input className={input} name="password" type="password" placeholder="Password"
               value={form.password} onChange={change} minLength={8} required />
        {error && <p role="alert" className="text-red-400">{error}</p>}
        <button disabled={busy} className="w-full rounded-lg bg-indigo-600 p-3 font-semibold disabled:opacity-50">
          {busy ? 'Please wait…' : isRegister ? 'Register' : 'Log in'}
        </button>
        <button type="button" className="text-sm text-indigo-300"
                onClick={() => { setIsRegister(!isRegister); setError('') }}>
          {isRegister ? 'Already have an account? Log in' : 'New here? Register'}
        </button>
      </form>
    </main>
  )
}