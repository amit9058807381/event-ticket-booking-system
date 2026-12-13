
import { useEffect, useState } from 'react'
import API from '../services/api'

function MyBookings() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchBookings = async () => {
    try {
      const response = await API.get('/bookings/my')
      setBookings(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Unable to load bookings.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchBookings()
  }, [])

  const cancelBooking = async (bookingId) => {
    const confirmed = window.confirm(
      'Are you sure you want to cancel this booking?'
    )

    if (!confirmed) return

    try {
      await API.delete(`/bookings/${bookingId}`)
      alert('Booking cancelled successfully.')
      fetchBookings()
    } catch (err) {
      alert(
        err.response?.data?.detail || 'Unable to cancel booking.'
      )
    }
  }

  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <main className="max-w-5xl mx-auto">
        <h1 className="text-3xl font-bold text-blue-600 mb-8">
          My Bookings
        </h1>

        {loading && <p>Loading bookings...</p>}

        {error && <p className="text-red-600">{error}</p>}

        {!loading && !error && bookings.length === 0 && (
          <p className="text-gray-600">You have no bookings yet.</p>
        )}

        <div className="space-y-4">
          {bookings.map((booking) => (
            <div
              key={booking._id}
              className="bg-white p-6 rounded-xl shadow flex flex-col md:flex-row md:items-center md:justify-between gap-4"
            >
              <div>
                <h2 className="text-xl font-bold">
                  {booking.event_name}
                </h2>

                <p className="text-gray-600 mt-2">
                  Tickets: {booking.tickets}
                </p>

                <p className="text-gray-600">
                  Total Price: ₹{booking.total_price}
                </p>

                <p className="text-gray-600">
                  Status: {booking.status}
                </p>

                <p className="text-sm text-gray-500 mt-1">
                  Booked on:{' '}
                  {new Date(booking.booking_date).toLocaleString()}
                </p>
              </div>

              {booking.status === 'confirmed' && (
                <button
                  onClick={() => cancelBooking(booking._id)}
                  className="bg-red-600 text-white px-5 py-2 rounded-lg hover:bg-red-700"
                >
                  Cancel Booking
                </button>
              )}
            </div>
          ))}
        </div>
      </main>
    </div>
  )
}

export default MyBookings
