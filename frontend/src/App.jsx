import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom"
import ProtectedRoute from "./components/ProtectedRoute"
import Layout from "./components/Layout"

import Login from "./pages/Login"
import Register from "./pages/Register"
import NotFound from "./pages/NotFound"
import Dashboard from "./pages/Dashboard"
import Courses from "./pages/Courses"
import CourseDetail from "./pages/CourseDetail"
import LessonPlayer from "./pages/LessonPlayer"
import Schedule from "./pages/Schedule"
import Inbox from "./pages/Inbox"
import Forums from "./pages/Forums"
import Profile from "./pages/Profile"
import CourseBuilder from "./pages/CourseBuilder"

function Logout() {
  localStorage.clear()
  return <Navigate to="/login" />
}

function RegisterAndLogout() {
  localStorage.clear()
  return <Register />
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Auth */}
        <Route path="/login"    element={<Login />} />
        <Route path="/logout"   element={<Logout />} />
        <Route path="/register" element={<RegisterAndLogout />} />

        {/* Lesson player — layout propio (sin sidebar de app) */}
        <Route
          path="/cursos/:courseId/leccion/:lessonId"
          element={
            <ProtectedRoute>
              <LessonPlayer />
            </ProtectedRoute>
          }
        />

        {/* App routes con Layout */}
        <Route path="/" element={<ProtectedRoute><Layout><Dashboard /></Layout></ProtectedRoute>} />
        <Route path="/cursos" element={<ProtectedRoute><Layout><Courses /></Layout></ProtectedRoute>} />
        <Route path="/cursos/nuevo" element={<ProtectedRoute><Layout><CourseBuilder /></Layout></ProtectedRoute>} />
        <Route path="/cursos/:courseId" element={<ProtectedRoute><Layout><CourseDetail /></Layout></ProtectedRoute>} />
        <Route path="/planificacion" element={<ProtectedRoute><Layout><Schedule /></Layout></ProtectedRoute>} />
        <Route path="/buzon" element={<ProtectedRoute><Layout><Inbox /></Layout></ProtectedRoute>} />
        <Route path="/foros" element={<ProtectedRoute><Layout><Forums /></Layout></ProtectedRoute>} />
        <Route path="/perfil" element={<ProtectedRoute><Layout><Profile /></Layout></ProtectedRoute>} />

        <Route path="*" element={<NotFound />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
