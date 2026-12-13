
import { useEffect, useState } from 'react'
import API from '../services/api'

function Events() {
  const [events, setEvents] = useState([])
  const [keyword, setKeyword] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchEvents = async (search = '') => {
    setLoading(true)
    setError('')

    try {
      const endpoint = search.trim()
        ? `/events/search?keyword=${encodeURIComponent(search)}`
        : '/events/'

      const response = await API.get(endpoint)
      setEvents(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Unable to load events.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchEvents()
  }, [])

  const handleSearch = (e) => {
    e.preventDefault()
    fetchEvents(keyword)
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-blue-600 text-white p-6">
        <h1 className="text-3xl font-bold text-center">
          Upcoming Events
        </h1>
        <p className="text-center mt-2">
          Find and book your favourite events
        </p>
      </header>

      <main className="max-w-6xl mx-auto p-6">
        <form onSubmit={handleSearch} className="flex gap-2 mb-8">
          <input
            type="text"
            placeholder="Search by event, venue or category..."
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            className="flex-1 p-3 border rounded-lg bg-white"
          />

          <button
            type="submit"
            className="bg-blue-600 text-white px-6 rounded-lg hover:bg-blue-700"
          >
            Search
          </button>
        </form>

        {loading && (
          <p className="text-center text-gray-600">Loading events...</p>
        )}

        {error && (
          <p className="text-center text-red-600">{error}</p>
        )}

        {!loading && !error && events.length === 0 && (
          <p className="text-center text-gray-600">
            No events found.
          </p>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {events.map((event) => (
            <div
              key={event._id}
              className="bg-white rounded-xl shadow p-6"
            >
              <span className="text-sm text-blue-600 font-semibold">
                {event.category}
              </span>

              <h2 className="text-xl font-bold mt-2">
                {event.name}
              </h2>

              <p className="text-gray-600 mt-2">
                Venue: {event.venue}
              </p>

              <p className="text-gray-600 mt-1">
                Date: {new Date(event.event_date).toLocaleString()}
              </p>

              <p className="text-gray-800 font-semibold mt-3">
                Ticket Price: ₹{event.ticket_price}
              </p>

              <p className="text-gray-600 mt-1">
                Seats Available: {event.seats_available}
              </p>
            </div>
          ))}
        </div>
      </main>
    </div>
  )
}

export default Events
