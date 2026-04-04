import { Navigate } from "react-router-dom"
import { jwtDecode } from "jwt-decode"
import api from "../api"
import { REFRESH_TOKEN, ACCESS_TOKEN } from "../constants"
import { useState, useEffect } from "react"
import { useUser } from "../context/UserContext"

function ProtectedRoute({ children }) {
  const [isAuthorized, setIsAuthorized] = useState(null)
  const { fetchUser } = useUser()

  useEffect(() => {
    auth().catch(() => setIsAuthorized(false))
  }, [])

  const refreshToken = async () => {
    const refreshToken = localStorage.getItem(REFRESH_TOKEN)
    try {
      const res = await api.post("/api/token/refresh/", { refresh: refreshToken })
      if (res.status === 200) {
        localStorage.setItem(ACCESS_TOKEN, res.data.access)
        setIsAuthorized(true)
      } else {
        setIsAuthorized(false)
      }
    } catch {
      setIsAuthorized(false)
    }
  }

  const auth = async () => {
    const token = localStorage.getItem(ACCESS_TOKEN)
    if (!token) {
      setIsAuthorized(false)
      return
    }
    const decoded = jwtDecode(token)
    if (decoded.exp < Date.now() / 1000) {
      await refreshToken()
    } else {
      setIsAuthorized(true)
    }
  }

  // Cuando la autorización se confirma, cargamos el usuario (solo si aún no está cargado)
  useEffect(() => {
    if (isAuthorized === true) {
      fetchUser()
    }
  }, [isAuthorized])

  if (isAuthorized === null) return <div className="auth-loading">Cargando...</div>

  return isAuthorized ? children : <Navigate to="/login" />
}

export default ProtectedRoute
