import { useState } from 'react'
import { api } from './api'

const field = 'rounded-lg bg-slate-800 p-2'
const button = 'rounded-lg bg-indigo-600 px-3 py-2 font-semibold'

/** Convert a UTC time to the local format a datetime input expects. */
function toLocalInput(iso) {
  if (!iso) return ''
  const date = new Date(iso)
  return new Date(date - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

export function EventForm({ event, onSaved, onClose }) {
  const [error, setError] = useState('')

  async function submit(e) {
    e.preventDefault()
    const data = Object.fromEntries(new FormData(e.target))
    const body = {
      ...data,
      starts_at: new Date(data.starts_at).toISOString(),
      price: Number(data.price),
      seats_available: Number(data.seats_available),
    }
    try {
      await api(event.id ? `/events/${event.id}` : '/events',
                { method: event.id ? 'PUT' : 'POST', body })
      onSaved('Event saved')
    } catch (err) {
      setError(err.message)
    }
  }

  const input = (name, label, props) => (
    <label className="grid gap-1 text-sm">
      {label}
      <input name={name} defaultValue={event[name]} required className={field} {...props} />
    </label>
  )

  return (
    <form onSubmit={submit} className="grid gap-3 rounded-2xl bg-slate-900 p-5 sm:grid-cols-2">
      {input('code', 'Event code')}
      {input('name', 'Name')}
      {input('venue', 'Venue')}
      <label className="grid gap-1 text-sm">
        Category
        <select name="category" defaultValue={event.category} className={field}>
          {['concert', 'conference', 'sports', 'theatre'].map((c) => <option key={c}>{c}</option>)}
        </select>
      </label>
      {input('starts_at', 'Date and time',
             { type: 'datetime-local', defaultValue: toLocalInput(event.starts_at) })}
      {input('price', 'Price (₹)', { type: 'number', min: 0 })}
      {input('seats_available', 'Seats available', { type: 'number', min: 0 })}
      {error && <p role="alert" className="text-red-400 sm:col-span-2">{error}</p>}
      <div className="flex gap-2 sm:col-span-2">
        <button className={button}>Save</button>
        <button type="button" onClick={onClose} className={field}>Close</button>
      </div>
    </form>
  )
}

export function AdminActions({ event, onEdit, onDone }) {
  async function run(path, options, success) {
    try {
      await api(path, options)
      onDone(success)
    } catch (err) {
      onDone(err.message)
    }
  }

  function addSeats(e) {
    e.preventDefault()
    const seats = Number(new FormData(e.target).get('seats'))
    run(`/events/${event.id}/add-seats`, { method: 'POST', body: { seats } }, 'Seats added')
  }

  function remove() {
    if (window.confirm(`Delete ${event.name}?`)) {
      run(`/events/${event.id}`, { method: 'DELETE' }, 'Event deleted')
    }
  }

  return (
    <div className="flex flex-wrap gap-2 border-t border-slate-800 pt-3">
      <form onSubmit={addSeats} className="flex gap-2">
        <input name="seats" type="number" min="1" required placeholder="Seats"
               className={`${field} w-24`} />
        <button className={field}>Add</button>
      </form>
      <button onClick={onEdit} className={field}>Edit</button>
      <button onClick={remove} className="rounded-lg bg-red-600 px-3 py-2">Delete</button>
    </div>
  )
}