import { useState, useEffect } from "react"
import { useParams, useNavigate, Link } from "react-router-dom"
import api from "../api"
import "./CourseDetail.css"

const TYPE_ICON = {
  video: (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>
  ),
  quiz: (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
  ),
  reading: (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>
  ),
}

const TYPE_LABEL = { video: "Vídeo", quiz: "Quiz", reading: "Lectura" }
const TYPE_COLOR = { video: "#4A6CF7", quiz: "#f59e0b", reading: "#10b981" }

function CheckIcon({ done }) {
  return done ? (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#10b981" strokeWidth="2.5"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
  ) : (
    <span className="lesson-circle" />
  )
}

function SectionAccordion({ section, courseId, defaultOpen }) {
  const navigate = useNavigate()
  const [open, setOpen] = useState(defaultOpen)
  const completed = section.lessons.filter(l => l.completed).length

  return (
    <div className="section">
      <button className="section__header" onClick={() => setOpen(o => !o)}>
        <div className="section__header-left">
          <span className={"section__chevron" + (open ? " section__chevron--open" : "")}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="6 9 12 15 18 9"/></svg>
          </span>
          <div>
            <p className="section__title">{section.title}</p>
            <p className="section__meta">{section.lessons.length} lecciones · {completed}/{section.lessons.length} completadas</p>
          </div>
        </div>
        <div className="section__progress-mini">
          <div className="progress-bar">
            <div
              className="progress-bar__fill"
              style={{
                width: section.lessons.length ? `${(completed / section.lessons.length) * 100}%` : "0%",
                background: "#4A6CF7"
              }}
            />
          </div>
        </div>
      </button>

      {open && (
        <ul className="section__lessons">
          {section.lessons.map(lesson => (
            <li
              key={lesson.id}
              className={"lesson-row" + (lesson.completed ? " lesson-row--done" : "")}
              onClick={() => navigate(`/cursos/${courseId}/leccion/${lesson.id}`)}
            >
              <CheckIcon done={lesson.completed} />
              <span className="lesson-row__icon" style={{ color: TYPE_COLOR[lesson.type] }}>
                {TYPE_ICON[lesson.type]}
              </span>
              <span className="lesson-row__title">{lesson.title}</span>
              <span className="lesson-row__type">{TYPE_LABEL[lesson.type]}</span>
              <span className="lesson-row__dur">
                <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                {lesson.duration} min
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

function CourseDetail() {
  const { courseId } = useParams()
  const navigate = useNavigate()
  const [course, setCourse]   = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError]     = useState(false)

  useEffect(() => {
    api.get(`/api/courses/${courseId}/`)
      .then(res => setCourse(res.data))
      .catch(() => setError(true))
      .finally(() => setLoading(false))
  }, [courseId])

  if (loading) return <div className="course-not-found"><p>Cargando...</p></div>
  if (error || !course) {
    return (
      <div className="course-not-found">
        <p>Curso no encontrado.</p>
        <Link to="/cursos">← Volver a Cursos</Link>
      </div>
    )
  }

  const allLessons     = (course.sections || []).flatMap(s => s.lessons)
  const completedCount = allLessons.filter(l => l.completed).length
  const totalMinutes   = allLessons.reduce((acc, l) => acc + (l.duration || 0), 0)
  const nextLesson     = allLessons.find(l => !l.completed) || allLessons[0]

  return (
    <div className="course-detail">
      <nav className="breadcrumb">
        <button className="breadcrumb__back" onClick={() => navigate("/cursos")}>
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="15 18 9 12 15 6"/></svg>
          Mis Cursos
        </button>
        <span className="breadcrumb__sep">/</span>
        <span className="breadcrumb__current">{course.title}</span>
      </nav>

      <div className="course-detail__layout">
        <div className="course-detail__main">
          <div className="course-hero" style={{ background: `linear-gradient(135deg, ${course.color}18, ${course.color}30)`, borderColor: `${course.color}30` }}>
            <div className="course-hero__icon" style={{ background: course.color }}>
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
                <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
              </svg>
            </div>
            <div className="course-hero__info">
              <h1 className="course-hero__title">{course.title}</h1>
              <p className="course-hero__sub">{course.subtitle}</p>
              <div className="course-hero__meta">
                <span>
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
                  {course.instructor}
                </span>
                <span>
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
                  {(course.sections || []).length} módulos
                </span>
                <span>
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="5 3 19 12 5 21 5 3"/></svg>
                  {allLessons.length} lecciones
                </span>
                <span>
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                  {totalMinutes} min
                </span>
              </div>
            </div>
          </div>

          <div className="card syllabus">
            <div className="card__header">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--primary)" strokeWidth="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
              <h2 className="card__title">Contenido del curso</h2>
              <span className="syllabus__summary">{completedCount}/{allLessons.length} completadas</span>
            </div>

            <div className="sections-list">
              {(course.sections || []).map((section, idx) => (
                <SectionAccordion
                  key={section.id}
                  section={section}
                  courseId={course.id}
                  defaultOpen={idx === 0}
                />
              ))}
            </div>
          </div>
        </div>

        <div className="course-detail__sidebar">
          <div className="card course-info-card">
            <div className="course-info-card__progress">
              <div className="ring-wrap">
                <svg width="80" height="80" viewBox="0 0 80 80">
                  <circle cx="40" cy="40" r="32" fill="none" stroke={`${course.color}22`} strokeWidth="8"/>
                  <circle
                    cx="40" cy="40" r="32"
                    fill="none"
                    stroke={course.color}
                    strokeWidth="8"
                    strokeLinecap="round"
                    strokeDasharray={`${2 * Math.PI * 32}`}
                    strokeDashoffset={`${2 * Math.PI * 32 * (1 - course.progress / 100)}`}
                    transform="rotate(-90 40 40)"
                  />
                </svg>
                <span className="ring-label">{course.progress}%</span>
              </div>
              <div>
                <p className="course-info-card__progress-title">Tu progreso</p>
                <p className="course-info-card__progress-sub">{completedCount} de {allLessons.length} lecciones</p>
              </div>
            </div>

            <div className="course-info-card__divider" />

            <ul className="course-info-stats">
              <li>
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
                <span>{(course.sections || []).length} módulos</span>
              </li>
              <li>
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="5 3 19 12 5 21 5 3"/></svg>
                <span>{allLessons.length} lecciones</span>
              </li>
              <li>
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                <span>{totalMinutes} min de contenido</span>
              </li>
              {course.certificate && (
                <li>
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="8" r="6"/><path d="M15.477 12.89L17 22l-5-3-5 3 1.523-9.11"/></svg>
                  <span>Certificado al completar</span>
                </li>
              )}
            </ul>

            <div className="course-info-card__divider" />

            {nextLesson && (
              <button
                className="course-info-card__cta"
                style={{ background: course.color }}
                onClick={() => navigate(`/cursos/${course.id}/leccion/${nextLesson.id}`)}
              >
                {course.progress > 0 && course.progress < 100
                  ? "Continuar curso"
                  : course.progress === 100
                  ? "Revisar curso"
                  : "Empezar curso"}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default CourseDetail
