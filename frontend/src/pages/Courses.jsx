import { useState, useEffect } from "react"
import { useNavigate } from "react-router-dom"
import api from "../api"
import { useUser } from "../context/UserContext"
import "./Courses.css"

const FILTERS = ["Todos", "En progreso", "Completados", "Sin empezar"]

const LESSON_TYPE_ICONS = {
  video:   <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>,
  quiz:    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>,
  reading: <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>,
}

function CourseCard({ course }) {
  const navigate = useNavigate()

  const statusLabel =
    course.progress === 100 ? "Completado" :
    course.progress > 0     ? "En progreso" : "Sin empezar"
  const statusClass =
    course.progress === 100 ? "badge--green" :
    course.progress > 0     ? "badge--blue"  : "badge--gray"

  return (
    <div className="course-card" onClick={() => navigate(`/cursos/${course.id}`)}>
      <div className="course-card__thumb" style={{ background: `linear-gradient(135deg, ${course.color}22, ${course.color}44)` }}>
        <div className="course-card__thumb-icon" style={{ background: course.color }}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
            <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
          </svg>
        </div>
        <span className={`badge ${statusClass}`}>{statusLabel}</span>
      </div>

      <div className="course-card__body">
        <h3 className="course-card__title">{course.title}</h3>
        <p className="course-card__subtitle">{course.subtitle}</p>

        <div className="course-card__meta">
          <span>
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            {course.instructor}
          </span>
          <span>
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
            {course.totalModules} módulos
          </span>
          <span>
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
            {course.totalMinutes} min
          </span>
        </div>

        <div className="course-card__progress">
          <div className="progress-bar">
            <div className="progress-bar__fill" style={{ width: `${course.progress}%`, background: course.color }} />
          </div>
          <span className="progress-bar__label">{course.progress}%</span>
        </div>
      </div>

      <div className="course-card__footer">
        {course.certificate && (
          <span className="cert-badge">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="8" r="6"/><path d="M15.477 12.89L17 22l-5-3-5 3 1.523-9.11"/></svg>
            Certificado
          </span>
        )}
        <button
          className="course-card__btn"
          style={{ background: course.color }}
          onClick={e => { e.stopPropagation(); navigate(`/cursos/${course.id}`) }}
        >
          {course.progress > 0 && course.progress < 100 ? "Continuar" : course.progress === 100 ? "Revisar" : "Empezar"}
        </button>
      </div>
    </div>
  )
}

function Courses() {
  const navigate = useNavigate()
  const { user }  = useUser()
  const [courses, setCourses] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter]   = useState("Todos")
  const [search, setSearch]   = useState("")

  const roles = user?.roles || []
  const canCreate = roles.includes("admin") || roles.includes("teacher") || user?.is_staff

  useEffect(() => {
    api.get("/api/courses/")
      .then(res => setCourses(res.data))
      .finally(() => setLoading(false))
  }, [])

  const filtered = courses.filter(c => {
    const matchSearch = c.title.toLowerCase().includes(search.toLowerCase()) ||
                        (c.instructor || "").toLowerCase().includes(search.toLowerCase())
    const matchFilter =
      filter === "Todos"       ? true :
      filter === "En progreso" ? c.progress > 0 && c.progress < 100 :
      filter === "Completados" ? c.progress === 100 :
      /* Sin empezar */          c.progress === 0
    return matchSearch && matchFilter
  })

  return (
    <div className="courses-page">
      <div className="courses-page__header">
        <div className="courses-page__header-icon">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
            <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
          </svg>
        </div>
        <div>
          <h1 className="courses-page__title">Mis Cursos</h1>
          <p className="courses-page__sub">Continúa tu aprendizaje donde lo dejaste.</p>
        </div>
      </div>

      <div className="courses-toolbar">
        {canCreate && (
          <button className="courses-add-btn" onClick={() => navigate("/cursos/nuevo")}>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
            Agregar curso
          </button>
        )}
        <div className="search-box">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
          <input
            type="text"
            placeholder="Buscar cursos o instructor..."
            value={search}
            onChange={e => setSearch(e.target.value)}
          />
        </div>
        <div className="filter-tabs">
          {FILTERS.map(f => (
            <button
              key={f}
              className={"filter-tab" + (filter === f ? " filter-tab--active" : "")}
              onClick={() => setFilter(f)}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="card courses-empty"><p>Cargando cursos...</p></div>
      ) : filtered.length > 0 ? (
        <div className="courses-grid">
          {filtered.map(c => <CourseCard key={c.id} course={c} />)}
        </div>
      ) : (
        <div className="card courses-empty">
          <svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#D1D5DB" strokeWidth="1.5"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
          <p>No se encontraron cursos.</p>
        </div>
      )}
    </div>
  )
}

export default Courses
