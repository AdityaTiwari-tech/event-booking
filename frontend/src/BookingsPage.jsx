import { useCallback, useEffect, useState } from 'react'
import { api } from './api'

export default function BookingsPage() {
  const [bookings, setBookings] = useState(null)
  const [message, setMessage] = useState('')

  const load = useCallback(
    () => api('/bookings/me').then(setBookings).catch((err) => setMessage(err.message)),
    [],
  )

  useEffect(() => { load() }, [load])

  async function cancel(booking) {
    if (!window.confirm(`Cancel your booking for ${booking.event.name}?`)) return
    try {
      await api(`/bookings/${booking.id}/cancel`, { method: 'POST' })
      setMessage('Booking cancelled')
    } catch (err) {
      setMessage(err.message)
    }
    await load()
  }

  return (
    <section className="space-y-4">
      {message && <p role="status" className="text-indigo-300">{message}</p>}
      {!bookings && <p>Loading…</p>}
      {bookings?.length === 0 && <p>You have no bookings yet.</p>}

      {bookings?.map((booking) => {
        const canCancel = booking.status === 'confirmed'
          && new Date(booking.event.starts_at) > new Date()

        return (
          <article key={booking.id}
                   className="flex flex-wrap items-center justify-between gap-3 rounded-2xl bg-slate-900 p-5">
            <div>
              <h2 className="text-xl font-bold">{booking.event.name}</h2>
              <p className="text-slate-400">
                {booking.event.venue} · {new Date(booking.event.starts_at).toLocaleString()}
              </p>
              <p>{booking.tickets} ticket(s) · ₹{booking.total_price}</p>
              <p className="text-sm text-slate-400">
                Booked {new Date(booking.booked_at).toLocaleString()} · {booking.status}
              </p>
            </div>
            {canCancel && (
              <button onClick={() => cancel(booking)}
                      className="rounded-lg bg-red-600 px-4 py-2 font-semibold">
                Cancel
              </button>
            )}
          </article>
        )
      })}
    </section>
  )
}