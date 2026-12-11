import { useCallback, useEffect, useState } from 'react'
import { api } from './api'
import { AdminControls } from './AdminControls'

const field = 'rounded-lg bg-slate-800 p-2'
const button = 'rounded-lg bg-indigo-600 px-4 py-2 font-semibold disabled:bg-slate-700'

function toQuery(form) {
  const filters = Object.fromEntries(new FormData(form))
  if (filters.date_from) filters.date_from = new Date(`${filters.date_from}T00:00:00`).toISOString()
  if (filters.date_to) filters.date_to = new Date(`${filters.date_to}T23:59:59`).toISOString()
  return new URLSearchParams(Object.entries(filters).filter(([, value]) => value)).toString()
}

function EventCard({ event, onBook ,children}) {
  const [busy, setBusy] = useState(false)
  const soldOut = event.seats_available === 0
  const started = new Date(event.starts_at) <= new Date()

  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    await onBook(event, Number(new FormData(e.target).get('tickets')))
    setBusy(false)
  }

  return (
    <article className="space-y-2 rounded-2xl bg-slate-900 p-5">
      <p className="text-sm uppercase text-indigo-300">{event.category}</p>
      <h2 className="text-xl font-bold">{event.name}</h2>
      <p className="text-slate-400">{event.venue}</p>
      <p>{new Date(event.starts_at).toLocaleString()}</p>
      <p>₹{event.price} · {event.seats_available} seats left</p>
      <form onSubmit={submit} className="flex gap-2">
        <input name="tickets" type="number" min="1" max={event.seats_available}
               defaultValue="1" required aria-label="Number of tickets"
               className={`${field} w-20`} />
        <button className={button} disabled={busy || soldOut || started}>
          {soldOut ? 'Sold out' : started ? 'Started' : 'Book'}
        </button>
      </form>
    </article>
  )
}

export default function EventsPage() {
  const [events, setEvents] = useState(null)
  const [query, setQuery] = useState('')
  const [message, setMessage] = useState('')

  const [editing, setEditing] = useState(null)

  function done(text){
    setEditing(null)
    setMessage(text)
    load()
  }
  const load = useCallback(
    () => api(query ? `/events/search?${query}` : '/events')
      .then(setEvents)
      .catch((err) => setMessage(err.message)),
    [query],
  )

  useEffect(() => { load() }, [load])

  async function book(event, tickets) {
    try {
      await api(`/events/${event.id}/book`, { method: 'POST', body: { tickets } })
      setMessage(`Booked ${tickets} ticket(s) for ${event.name}`)
    } catch (err) {
      setMessage(err.message)
    }
    await load()
  }

  return (
    <section className="space-y-6">
      {isAdmin && <button onClick={() => setEditing({})} className={button}>Add event</button>}
      {editing && (
        <EventForm key={editing.id ?? 'new'} event={editing}
                   onSaved={done} onClose={() => setEditing(null)} />
      )}
      <form className="flex flex-wrap gap-2"
            onSubmit={(e) => { e.preventDefault(); setQuery(toQuery(e.target)) }}
            onReset={() => setQuery('')}>
        <input name="name" placeholder="Name" className={field} />
        <input name="venue" placeholder="Venue" className={field} />
        <select name="category" aria-label="Category" className={field}>
          <option value="">All categories</option>
          {['concert', 'conference', 'sports', 'theatre'].map((c) => <option key={c}>{c}</option>)}
        </select>
        <input name="date_from" type="date" aria-label="From date" className={field} />
        <input name="date_to" type="date" aria-label="To date" className={field} />
        <input name="min_price" type="number" min="0" placeholder="Min ₹" className={`${field} w-28`} />
        <input name="max_price" type="number" min="0" placeholder="Max ₹" className={`${field} w-28`} />
        <button className={button}>Search</button>
        <button type="reset" className={field}>Clear</button>
      </form>

      {message && <p role="status" className="text-indigo-300">{message}</p>}
      {!events && <p>Loading…</p>}
      {events?.length === 0 && <p>No upcoming events found.</p>}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
               {events?.map((event) => (
          <EventCard key={event.id} event={event} onBook={book}>
            {isAdmin && (
              <AdminActions event={event} onDone={done}
                            onEdit={() => { setEditing(event); window.scrollTo(0, 0) }} />
            )}
          </EventCard>
        ))}
      </div>
    </section>
  )
}