import { createContext, useContext, useState, useCallback } from "react"
import api from "../api"

const UserContext = createContext(null)

export function UserProvider({ children }) {
  const [user, setUser] = useState(null)      // null = no cargado, false = no autenticado
  const [loading, setLoading] = useState(false)

  const fetchUser = useCallback(async () => {
    setLoading(true)
    try {
      const res = await api.get("/api/users/me/")
      setUser(res.data)
    } catch {
      setUser(false)
    } finally {
      setLoading(false)
    }
  }, [])

  const clearUser = useCallback(() => setUser(false), [])

  return (
    <UserContext.Provider value={{ user, loading, fetchUser, clearUser }}>
      {children}
    </UserContext.Provider>
  )
}

export function useUser() {
  return useContext(UserContext)
}
