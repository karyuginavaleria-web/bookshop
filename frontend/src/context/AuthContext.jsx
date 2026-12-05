
import { createContext, useContext, useEffect, useState } from 'react'

const AuthContext = createContext(null)

const API = '/api/auth/'

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const access = localStorage.getItem('access')

    if (!access) {
      setLoading(false)
      return
    }

    fetch(`${API}me/`, {
      headers: { Authorization: `Bearer ${access}` },
    })
      .then(async (response) => {
        if (!response.ok) throw new Error('Сессия истекла')
        return response.json()
      })
      .then(setUser)
      .catch(() => {
        localStorage.removeItem('access')
        localStorage.removeItem('refresh')
      })
      .finally(() => setLoading(false))
  }, [])

  async function login(username, password) {
    const response = await fetch(`${API}token/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || 'Неверный логин или пароль')
    }

    localStorage.setItem('access', data.access)
    localStorage.setItem('refresh', data.refresh)

    const userResponse = await fetch(`${API}me/`, {
      headers: { Authorization: `Bearer ${data.access}` },
    })

    if (!userResponse.ok) throw new Error('Не удалось загрузить профиль')

    setUser(await userResponse.json())
  }

  function logout() {
    localStorage.removeItem('access')
    localStorage.removeItem('refresh')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth должен вызываться внутри AuthProvider')
  return context
}
