
import { createContext, useContext, useState } from 'react'
import API from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const savedUser = localStorage.getItem('user')
    return savedUser ? JSON.parse(savedUser) : null
  })

  const login = async (email, password) => {
    const response = await API.post('/auth/login', {
      email,
      password,
    })

    const token = response.data.access_token

    localStorage.setItem('access_token', token)

    const payload = JSON.parse(atob(token.split('.')[1]))

    const userData = {
      id: payload.sub,
      email: payload.email,
      role: payload.role,
    }

    localStorage.setItem('user', JSON.stringify(userData))
    setUser(userData)

    return userData
  }

  const logout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
