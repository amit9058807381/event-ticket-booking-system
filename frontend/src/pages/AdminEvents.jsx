
import { useEffect, useState } from 'react'
import API from '../services/api'

const initialForm = {
  event_code: '',
  name: '',
  venue: '',
  category: '',
  event_date: '',
  ticket_price: '',
  seats_available: '',
}

function AdminEvents() {
  const [events, setEvents] = useState([])
  const [formData, setFormData] = useState(initialForm)
  const [editingId, setEditingId] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const fetchEvents = async () => {
    try {
      const response = await API.get('/events/')
      setEvents(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Unable to load events.')
    }
  }

  useEffect(() => {
    fetchEvents()
  }, [])

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    })
  }

  const resetForm = () => {
    setFormData(initialForm)
    setEditingId(null)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    const eventData = {
      ...formData,
      event_date: new Date(formData.event_date).toISOString(),
      ticket_price: Number(formData.ticket_price),
      seats_available: Number(formData.seats_available),
    }

    try {
      if (editingId) {
        const { event_code, ...updateData } = eventData
        await API.put(`/events/${editingId}`, updateData)
        alert('Event updated successfully.')
      } else {
        await API.post('/events/', eventData)
        alert('Event created successfully.')
      }

      resetForm()
      fetchEvents()
    } catch (err) {
      setError(err.response?.data?.detail || 'Operation failed.')
    } finally {
      setLoading(false)
    }
  }

  const editEvent = (event) => {
    setEditingId(event._id)
    setFormData({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      event_date: new Date(event.event_date).toISOString().slice(0, 16),
      ticket_price: event.ticket_price,
      seats_available: event.seats_available,
    })
  }

  const deleteEvent = async (eventId) => {
    if (!window.confirm('Are you sure you want to delete this event?')) {
      return
    }

    try {
      await API.delete(`/events/${eventId}`)
      alert('Event deleted successfully.')
      fetchEvents()
    } catch (err) {
      alert(err.response?.data?.detail || 'Unable to delete event.')
    }
  }

  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <main className="max-w-6xl mx-auto">
        <h1 className="text-3xl font-bold text-blue-600 mb-6">
          Admin Event Management
        </h1>

        <form
          onSubmit={handleSubmit}
          className="bg-white p-6 rounded-xl shadow mb-8 grid grid-cols-1 md:grid-cols-2 gap-4"
        >
          <h2 className="text-xl font-bold md:col-span-2">
            {editingId ? 'Update Event' : 'Create New Event'}
          </h2>

          {[
            ['event_code', 'Event Code'],
            ['name', 'Event Name'],
            ['venue', 'Venue'],
            ['category', 'Category'],
          ].map(([name, placeholder]) => (
            <input
              key={name}
              name={name}
              placeholder={placeholder}
              value={formData[name]}
              onChange={handleChange}
              required
              disabled={editingId && name === 'event_code'}
              className="border p-3 rounded-lg"
            />
          ))}

          <label className="text-sm text-gray-600">
            Event Date and Time
            <input
              type="datetime-local"
              name="event_date"
              value={formData.event_date}
              onChange={handleChange}
              required
              className="border p-3 rounded-lg w-full mt-1"
            />
          </label>

          <input
            type="number"
            name="ticket_price"
            placeholder="Ticket Price"
            value={formData.ticket_price}
            onChange={handleChange}
            min="0.01"
            step="0.01"
            required
            className="border p-3 rounded-lg"
          />

          <input
            type="number"
            name="seats_available"
            placeholder="Seats Available"
            value={formData.seats_available}
            onChange={handleChange}
            min="0"
            step="1"
            required
            className="border p-3 rounded-lg"
          />

          <div className="md:col-span-2 flex gap-3">
            <button
              type="submit"
              disabled={loading}
              className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50"
            >
              {loading
                ? 'Saving...'
                : editingId
                  ? 'Update Event'
                  : 'Create Event'}
            </button>

            {editingId && (
              <button
                type="button"
                onClick={resetForm}
                className="bg-gray-500 text-white px-6 py-3 rounded-lg"
              >
                Cancel Edit
              </button>
            )}
          </div>

          {error && (
            <p className="text-red-600 md:col-span-2">{error}</p>
          )}
        </form>

        <h2 className="text-2xl font-bold mb-4">All Events</h2>

        <div className="space-y-4">
          {events.map((event) => (
            <div
              key={event._id}
              className="bg-white p-5 rounded-xl shadow flex flex-col md:flex-row md:justify-between gap-4"
            >
              <div>
                <h3 className="font-bold text-lg">{event.name}</h3>
                <p className="text-gray-600">{event.event_code}</p>
                <p className="text-gray-600">{event.venue}</p>
                <p className="text-gray-600">
                  Price: ₹{event.ticket_price} | Seats: {event.seats_available}
                </p>
              </div>

              <div className="flex gap-2">
                <button
                  onClick={() => editEvent(event)}
                  className="bg-yellow-500 text-white px-4 py-2 rounded-lg"
                >
                  Edit
                </button>

                <button
                  onClick={() => deleteEvent(event._id)}
                  className="bg-red-600 text-white px-4 py-2 rounded-lg"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      </main>
    </div>
  )
}

export default AdminEvents
