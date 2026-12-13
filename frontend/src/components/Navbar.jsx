
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <nav className="bg-white shadow-md px-6 py-4">
      <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-4">
        <Link to="/events" className="text-xl font-bold text-blue-600">
          Event Booking
        </Link>

        <div className="flex flex-wrap items-center gap-5">
          <Link to="/events" className="text-gray-700 hover:text-blue-600">
            Events
          </Link>

          {user && (
            <Link
              to="/my-bookings"
              className="text-gray-700 hover:text-blue-600"
            >
              My Bookings
            </Link>
          )}

          {user?.role === 'admin' && (
            <Link
              to="/admin"
              className="text-gray-700 hover:text-blue-600"
            >
              Admin
            </Link>
          )}

          {user ? (
            <>
              <span className="text-sm text-gray-500">
                {user.email}
              </span>

              <button
                onClick={handleLogout}
                className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="text-blue-600">
                Login
              </Link>

              <Link
                to="/register"
                className="bg-blue-600 text-white px-4 py-2 rounded-lg"
              >
                Register
              </Link>
            </>
          )}
        </div>
      </div>
    </nav>
  )
}

export default Navbar
