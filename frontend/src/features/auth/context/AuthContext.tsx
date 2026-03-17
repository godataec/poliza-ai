import { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { jwtDecode } from 'jwt-decode'
import { useNavigate } from 'react-router-dom'
import type { AuthContextType, JWTPayload, User } from '../../../types/auth'

export const AuthContext = createContext<AuthContextType>({
  user: null,
  token: null,
  isAuthenticated: false,
  logout: () => {},
})

function tokenToUser(payload: JWTPayload): User {
  return {
    id: payload.sub,
    openUserId: payload.user,
    email: payload.email,
    name: payload.name,
    role: payload.roles?.[0] ?? '',
    isActive: true,
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const navigate = useNavigate()
  const [token, setToken] = useState<string | null>(() =>
    localStorage.getItem('access_token')
  )
  const [user, setUser] = useState<User | null>(() => {
    const stored = localStorage.getItem('access_token')
    if (!stored) return null
    try {
      const payload = jwtDecode<JWTPayload>(stored)
      if (payload.exp < Date.now() / 1000) return null
      return tokenToUser(payload)
    } catch {
      return null
    }
  })

  useEffect(() => {
    if (!token) {
      setUser(null)
      return
    }
    try {
      const payload = jwtDecode<JWTPayload>(token)
      if (payload.exp < Date.now() / 1000) {
        localStorage.removeItem('access_token')
        setToken(null)
        setUser(null)
        navigate('/login')
        return
      }
      setUser(tokenToUser(payload))
    } catch {
      localStorage.removeItem('access_token')
      setToken(null)
      setUser(null)
      navigate('/login')
    }
  }, [token, navigate])

  const logout = () => {
    localStorage.removeItem('access_token')
    setToken(null)
    setUser(null)
    navigate('/login')
  }

  return (
    <AuthContext.Provider
      value={{ user, token, isAuthenticated: !!user, logout }}
    >
      {children}
    </AuthContext.Provider>
  )
}
