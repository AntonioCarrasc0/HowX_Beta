import { useState, useEffect, useCallback } from "react"
import { useParams, useNavigate, Link } from "react-router-dom"
import api from "../api"
import { useTheme } from "../hooks/useTheme"
import "./LessonPlayer.css"

/* ---- Bunny.net embed ---- */
function BunnyPlayer({ libraryId, videoId }) {
  if (!libraryId || !videoId) return null
  const src = `https://iframe.mediadelivery.net/embed/${libraryId}/${videoId}?autoplay=false&loop=false&muted=false&preload=true`
  return (
    <div className="bunny-wrap">
      <iframe
        src={src}
        title="Lección en vídeo"
        className="bunny-iframe"
        allow="accelerometer; gyroscope; autoplay; encrypted-media; picture-in-picture"
        allowFullScreen
      />
    </div>
  )
}

function NavLesson({ lesson, courseId, isActive }) {
  const navigate = useNavigate()
  return (
    <li
      className={"nav-lesson" + (isActive ? " nav-lesson--active" : "") + (lesson.completed ? " nav-lesson--done" : "")}
      onClick={() => navigate(`/cursos/${courseId}/leccion/${lesson.id}`)}
    >
      <span className="nav-lesson__check">
        {lesson.completed ? (
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#10b981" strokeWidth="3"><polyline points="20 6 9 17 4 12"/></svg>
        ) : (
          <span className="nav-lesson__dot" />
        )}
      </span>
      <span className="nav-lesson__title">{lesson.title}</span>
      {lesson.type === "video" && (
        <svg className="nav-lesson__type-icon" width="10" height="10" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>
      )}
    </li>
  )
}

function NavSection({ section, courseId, activeLessonId, defaultOpen }) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <div className="nav-section">
      <button className="nav-section__header" onClick={() => setOpen(o => !o)}>
        <svg
          className={"nav-section__chevron" + (open ? " nav-section__chevron--open" : "")}
          width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3"
        >
          <polyline points="6 9 12 15 18 9"/>
        </svg>
        <span>{section.title}</span>
      </button>
      {open && (
        <ul className="nav-section__lessons">
          {section.lessons.map(l => (
            <NavLesson
              key={l.id}
              lesson={l}
              courseId={courseId}
              isActive={l.id === Number(activeLessonId)}
            />
          ))}
        </ul>
      )}
    </div>
  )
}

function LessonPlayer() {
  const { courseId, lessonId } = useParams()
  const navigate = useNavigate()
  const { theme, toggle } = useTheme()

  const [course, setCourse]   = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError]     = useState(false)
  const [completing, setCompleting] = useState(false)

  const loadCourse = useCallback(() => {
    return api.get(`/api/courses/${courseId}/`)
      .then(res => setCourse(res.data))
      .catch(() => setError(true))
  }, [courseId])

  useEffect(() => {
    setLoading(true)
    loadCourse().finally(() => setLoading(false))
  }, [loadCourse])

  if (loading) return <div className="lp-error">Cargando...</div>
  if (error || !course) return <div className="lp-error">Curso no encontrado. <Link to="/cursos">Volver</Link></div>

  const allLessons = course.sections.flatMap(s => s.lessons)
  const lesson     = allLessons.find(l => l.id === Number(lessonId))
  if (!lesson) return <div className="lp-error">Lección no encontrada. <Link to={`/cursos/${courseId}`}>Volver al curso</Link></div>

  const section    = course.sections.find(s => s.lessons.some(l => l.id === lesson.id))
  const idx        = allLessons.findIndex(l => l.id === lesson.id)
  const prev       = idx > 0 ? allLessons[idx - 1] : null
  const next       = idx < allLessons.length - 1 ? allLessons[idx + 1] : null
  const completedCount = allLessons.filter(l => l.completed).length

  async function handleComplete() {
    if (completing) return
    setCompleting(true)
    try {
      if (lesson.completed) {
        await api.delete(`/api/courses/${courseId}/lessons/${lessonId}/complete/`)
      } else {
        await api.post(`/api/courses/${courseId}/lessons/${lessonId}/complete/`)
      }
      await loadCourse()
    } finally {
      setCompleting(false)
    }
  }

  return (
    <div className="lp">
      <header className="lp-topbar">
        <button className="lp-back" onClick={() => navigate(`/cursos/${courseId}`)}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="15 18 9 12 15 6"/></svg>
          <span>{course.title}</span>
        </button>
        <div className="lp-topbar__center">
          <span className="lp-topbar__section">{section?.title}</span>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="9 18 15 12 9 6"/></svg>
          <span className="lp-topbar__lesson">{lesson.title}</span>
        </div>
        <div className="lp-topbar__right">
          <span className="lp-progress-badge">{completedCount}/{allLessons.length} lecciones</span>
          <button className="lp-theme-btn" onClick={toggle} title={theme === "dark" ? "Modo claro" : "Modo oscuro"}>
            {theme === "dark" ? (
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>
            ) : (
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
            )}
          </button>
        </div>
      </header>

      <div className="lp-body">
        <aside className="lp-nav">
          <div className="lp-nav__header">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/></svg>
            <span>Contenido del curso</span>
          </div>

          <div className="lp-nav__progress">
            <div className="progress-bar">
              <div className="progress-bar__fill" style={{ width: `${course.progress}%`, background: course.color }} />
            </div>
            <span>{course.progress}% completado</span>
          </div>

          <div className="lp-nav__sections">
            {course.sections.map(s => (
              <NavSection
                key={s.id}
                section={s}
                courseId={course.id}
                activeLessonId={lessonId}
                defaultOpen={s.id === section?.id}
              />
            ))}
          </div>
        </aside>

        <main className="lp-content">
          {lesson.type === "video" ? (
            <BunnyPlayer libraryId={lesson.bunnyLibraryId} videoId={lesson.bunnyVideoId} />
          ) : lesson.type === "quiz" ? (
            <div className="lp-placeholder lp-placeholder--quiz">
              <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#f59e0b" strokeWidth="1.5"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
              <p>Quiz interactivo</p>
              <span>Próximamente disponible.</span>
            </div>
          ) : (
            <div className="lp-placeholder lp-placeholder--reading">
              <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#10b981" strokeWidth="1.5"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>
              <p>Lectura</p>
              <span>El contenido de texto aparecerá aquí.</span>
            </div>
          )}

          <div className="lp-info">
            <div className="lp-info__header">
              <div>
                <h1 className="lp-info__title">{lesson.title}</h1>
                <div className="lp-info__meta">
                  <span className="lp-info__type-tag" style={{ background: lesson.type === "video" ? "#EEF1FD" : lesson.type === "quiz" ? "#FEF3C7" : "#D1FAE5", color: lesson.type === "video" ? "#4A6CF7" : lesson.type === "quiz" ? "#d97706" : "#059669" }}>
                    {lesson.type === "video" ? "Vídeo" : lesson.type === "quiz" ? "Quiz" : "Lectura"}
                  </span>
                  <span className="lp-info__dur">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                    {lesson.duration} min
                  </span>
                  <span className="lp-info__module">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
                    {section?.title}
                  </span>
                </div>
              </div>
              <button
                className={`lp-complete-btn${lesson.completed ? " lp-complete-btn--done" : ""}`}
                onClick={handleComplete}
                disabled={completing}
              >
                {lesson.completed ? (
                  <>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3"><polyline points="20 6 9 17 4 12"/></svg>
                    Completada
                  </>
                ) : completing ? "Guardando..." : "Marcar como completada"}
              </button>
            </div>
          </div>

          <div className="lp-nav-btns">
            {prev ? (
              <button className="lp-nav-btn lp-nav-btn--prev" onClick={() => navigate(`/cursos/${courseId}/leccion/${prev.id}`)}>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="15 18 9 12 15 6"/></svg>
                <div><p>Anterior</p><span>{prev.title}</span></div>
              </button>
            ) : <div />}

            {next && (
              <button className="lp-nav-btn lp-nav-btn--next" onClick={() => navigate(`/cursos/${courseId}/leccion/${next.id}`)}>
                <div><p>Siguiente</p><span>{next.title}</span></div>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="9 18 15 12 9 6"/></svg>
              </button>
            )}
          </div>
        </main>
      </div>
    </div>
  )
}

export default LessonPlayer
