import { useState } from 'react'
import { BrowserRouter, NavLink, Navigate, Route, Routes } from 'react-router-dom'
import AuthPage from './AuthPage'
import BookingsPage from './BookingsPage'
import EventsPage from './EventsPage'

const link = ({ isActive }) => (isActive ? 'text-indigo-300 font-semibold' : 'text-slate-300')

export default function App() {
  const [role, setRole] = useState(localStorage.getItem('role'))

  function login(data) {
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('role', data.role)
    setRole(data.role)
  }

  function logout() {
    localStorage.clear()
    setRole(null)
  }

  return (
    <BrowserRouter>
      {!role ? (
        <Routes>
          <Route path="/login" element={<AuthPage onLogin={login} />} />
          <Route path="*" element={<Navigate to="/login" />} />
        </Routes>
      ) : (
        <main className="min-h-screen bg-slate-950 p-4 text-white sm:p-8">
          <header className="mb-6 flex flex-wrap items-center justify-between gap-3">
            <h1 className="text-2xl font-bold">Event Tickets</h1>
            <nav className="flex items-center gap-4">
              <NavLink to="/" className={link}>Events</NavLink>
              <NavLink to="/bookings" className={link}>My Bookings</NavLink>
              <button onClick={logout} className="rounded-lg bg-slate-800 px-4 py-2">Log out</button>
            </nav>
          </header>
          <Routes>
            <Route path="/" element={<EventsPage />} />
            <Route path="/bookings" element={<BookingsPage />} />
            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
          <Route path="/" element={<EventsPage isAdmin={role === 'admin'} />} />
        </main>
      )}
    </BrowserRouter>
  )
}