import React from "react" // Para poder usar JSX (en muchos setups modernos ni siquiera hace falta importarlo, pero no molesta).
import {BrowserRouter, Routes, Route, Navigate} from "react-router-dom"
  // BrowserRouter envuelve toda la app y permite usar rutas basadas en la URL del navegador.
  // Routes: contenedor de todas tus rutas.
  // Route: define cada ruta individual (path → element).
  // Navigate: se usa para redirigir a otra ruta (por ejemplo, al hacer logout).
// Importamos nuestras páginas y el wrapper de seguridad.
import Login from "./pages/Login"
import Register from "./pages/Register"
import NotFound from "./pages/NotFound"
import Home from "./pages/Home"
import HomePage from "./pages/HomePage"
import ProtectedRoute from "./components/ProtectedRoute"

// Funcion Logout para cerrar sesion. 
function Logout() {
  localStorage.clear() // Eliminamos las variables internas con los tokens. 
  return <Navigate to = "/login" /> // Redirigimos a la página de Login. 
}

// Función Registro y Logout
function RegisterAndLogout() {
  localStorage.clear() // Eliminamos las variables internas con los tokens. 
  return < Register /> // Redirigimos a la página de registro. 
  /* Cuando registramos un nuevo user, debemos limpiar el localStorage para evitar
  enviar por error access tokens de la sesion previa; esto produciría un error. */
}

// En la función App definimos la navegación entre los diferentes componentes: 
function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route
          path = "/"
          element = {
            <ProtectedRoute>
              <HomePage /> 
            </ProtectedRoute>
          }
        />
        <Route path = "/login" element = {<Login />} />
        <Route path = "/logout" element = {<Logout />} />
        <Route path = "/register" element = {<RegisterAndLogout />} />
        <Route path = "*" element = {<NotFound />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
