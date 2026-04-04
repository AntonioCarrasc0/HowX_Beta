import { useState } from "react"
import { useNavigate } from "react-router-dom"
import api from "../api"
import "./CourseBuilder.css"

/* ---- Constants ---- */
const COLORS = [
  "#4A6CF7", "#10b981", "#f59e0b", "#ef4444",
  "#8b5cf6", "#ec4899", "#06b6d4", "#f97316",
]

const MODALITIES = [
  { value: "online",    label: "Online",         icon: "🌐" },
  { value: "live",      label: "Live Streaming",  icon: "📡" },
  { value: "in_person", label: "Presencial",      icon: "🏫" },
  { value: "hybrid",    label: "Híbrido",         icon: "🔀" },
]

const LESSON_TYPES = [
  { value: "video",   label: "Vídeo" },
  { value: "quiz",    label: "Quiz" },
  { value: "reading", label: "Lectura" },
]

/* ---- Step indicator ---- */
function Steps({ current }) {
  const steps = ["Información básica", "Contenido del curso", "Revisión"]
  return (
    <div className="cb-steps">
      {steps.map((s, i) => (
        <div key={i} className={"cb-step" + (i < current ? " cb-step--done" : i === current ? " cb-step--active" : "")}>
          <div className="cb-step__num">
            {i < current
              ? <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3"><polyline points="20 6 9 17 4 12"/></svg>
              : i + 1}
          </div>
          <span>{s}</span>
          {i < steps.length - 1 && <div className="cb-step__line" />}
        </div>
      ))}
    </div>
  )
}

/* ---- Step 1: Basic info ---- */
function StepBasic({ data, onChange }) {
  const set = (k, v) => onChange({ ...data, [k]: v })

  return (
    <div className="cb-form">
      <div className="cb-form__row">
        <div className="cb-field">
          <label className="cb-label">Título del curso *</label>
          <input
            className="cb-input"
            placeholder="Ej: Diseño UX/UI desde cero"
            value={data.title}
            onChange={e => set("title", e.target.value)}
          />
        </div>
        <div className="cb-field">
          <label className="cb-label">Instructor *</label>
          <input
            className="cb-input"
            placeholder="Nombre del docente"
            value={data.instructor}
            onChange={e => set("instructor", e.target.value)}
          />
        </div>
      </div>

      <div className="cb-field">
        <label className="cb-label">Subtítulo</label>
        <input
          className="cb-input"
          placeholder="Breve descripción para la tarjeta del curso"
          value={data.subtitle}
          onChange={e => set("subtitle", e.target.value)}
        />
      </div>

      <div className="cb-field">
        <label className="cb-label">Descripción</label>
        <textarea
          className="cb-input cb-textarea"
          placeholder="Describe los objetivos, contenido y a quién va dirigido..."
          value={data.description}
          onChange={e => set("description", e.target.value)}
          rows={4}
        />
      </div>

      <div className="cb-form__row">
        <div className="cb-field">
          <label className="cb-label">Modalidad</label>
          <div className="cb-modality-grid">
            {MODALITIES.map(m => (
              <button
                key={m.value}
                type="button"
                className={"cb-modality-btn" + (data.modality === m.value ? " cb-modality-btn--active" : "")}
                onClick={() => set("modality", m.value)}
              >
                <span className="cb-modality-btn__icon">{m.icon}</span>
                {m.label}
              </button>
            ))}
          </div>
        </div>

        <div className="cb-field">
          <label className="cb-label">Color del curso</label>
          <div className="cb-colors">
            {COLORS.map(c => (
              <button
                key={c}
                type="button"
                className={"cb-color" + (data.color === c ? " cb-color--active" : "")}
                style={{ background: c }}
                onClick={() => set("color", c)}
              >
                {data.color === c && (
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="3"><polyline points="20 6 9 17 4 12"/></svg>
                )}
              </button>
            ))}
          </div>
          <div className="cb-color-preview" style={{ borderColor: data.color, color: data.color }}>
            Vista previa: <strong>{data.title || "Nombre del curso"}</strong>
          </div>
        </div>
      </div>

      <div className="cb-form__row">
        <div className="cb-field">
          <label className="cb-label">Precio (€)</label>
          <input
            className="cb-input"
            type="number"
            min="0"
            step="0.01"
            placeholder="0.00"
            value={data.price}
            onChange={e => set("price", e.target.value)}
          />
        </div>
        <div className="cb-field cb-field--toggle">
          <label className="cb-label">Opciones</label>
          <div className="cb-toggles">
            <label className="cb-toggle">
              <input
                type="checkbox"
                checked={data.has_certificate}
                onChange={e => set("has_certificate", e.target.checked)}
              />
              <span className="cb-toggle__track" />
              <span className="cb-toggle__label">Emitir certificado al completar</span>
            </label>
          </div>
        </div>
      </div>
    </div>
  )
}

/* ---- Step 2: Sections + Lessons ---- */
function LessonRow({ lesson, onChange, onRemove }) {
  const set = (k, v) => onChange({ ...lesson, [k]: v })
  return (
    <div className="cb-lesson">
      <input
        className="cb-input cb-lesson__title"
        placeholder="Título de la lección"
        value={lesson.title}
        onChange={e => set("title", e.target.value)}
      />
      <select
        className="cb-select"
        value={lesson.type}
        onChange={e => set("type", e.target.value)}
      >
        {LESSON_TYPES.map(t => (
          <option key={t.value} value={t.value}>{t.label}</option>
        ))}
      </select>
      <input
        className="cb-input cb-lesson__dur"
        type="number"
        min="0"
        placeholder="min"
        value={lesson.duration}
        onChange={e => set("duration", e.target.value)}
        title="Duración en minutos"
      />
      {lesson.type === "video" && (
        <input
          className="cb-input cb-lesson__vid"
          placeholder="Bunny Video ID"
          value={lesson.bunnyVideoId}
          onChange={e => set("bunnyVideoId", e.target.value)}
        />
      )}
      <button type="button" className="cb-lesson__remove" onClick={onRemove} title="Eliminar lección">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
      </button>
    </div>
  )
}

function SectionBlock({ section, sectionIndex, onChange, onRemove }) {
  const set = (k, v) => onChange({ ...section, [k]: v })

  function addLesson() {
    set("lessons", [...section.lessons, { title: "", type: "video", duration: 0, bunnyLibraryId: "", bunnyVideoId: "" }])
  }
  function updateLesson(i, updated) {
    const lessons = [...section.lessons]
    lessons[i] = updated
    set("lessons", lessons)
  }
  function removeLesson(i) {
    set("lessons", section.lessons.filter((_, idx) => idx !== i))
  }

  return (
    <div className="cb-section">
      <div className="cb-section__header">
        <div className="cb-section__num">Módulo {sectionIndex + 1}</div>
        <input
          className="cb-input cb-section__title"
          placeholder={`Ej: Introducción al curso`}
          value={section.title}
          onChange={e => set("title", e.target.value)}
        />
        <button type="button" className="cb-section__remove" onClick={onRemove} title="Eliminar módulo">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4h6v2"/></svg>
        </button>
      </div>

      <div className="cb-lessons">
        {section.lessons.length > 0 && (
          <div className="cb-lessons__header">
            <span>Título</span>
            <span>Tipo</span>
            <span>Min</span>
            <span>Bunny ID</span>
            <span />
          </div>
        )}
        {section.lessons.map((l, i) => (
          <LessonRow
            key={i}
            lesson={l}
            onChange={updated => updateLesson(i, updated)}
            onRemove={() => removeLesson(i)}
          />
        ))}
        <button type="button" className="cb-add-lesson" onClick={addLesson}>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          Añadir lección
        </button>
      </div>
    </div>
  )
}

function StepContent({ sections, onChange }) {
  function addSection() {
    onChange([...sections, { title: "", lessons: [] }])
  }
  function updateSection(i, updated) {
    const s = [...sections]
    s[i] = updated
    onChange(s)
  }
  function removeSection(i) {
    onChange(sections.filter((_, idx) => idx !== i))
  }

  return (
    <div className="cb-content-step">
      {sections.map((s, i) => (
        <SectionBlock
          key={i}
          section={s}
          sectionIndex={i}
          onChange={updated => updateSection(i, updated)}
          onRemove={() => removeSection(i)}
        />
      ))}
      <button type="button" className="cb-add-section" onClick={addSection}>
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
        Añadir módulo
      </button>
    </div>
  )
}

/* ---- Step 3: Review ---- */
function StepReview({ basic, sections }) {
  const totalLessons = sections.reduce((acc, s) => acc + s.lessons.length, 0)
  const totalMinutes = sections.reduce((acc, s) =>
    acc + s.lessons.reduce((a, l) => a + (Number(l.duration) || 0), 0), 0)

  return (
    <div className="cb-review">
      <div className="cb-review__hero" style={{ borderColor: basic.color + "40", background: basic.color + "10" }}>
        <div className="cb-review__badge" style={{ background: basic.color }}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
            <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
          </svg>
        </div>
        <div>
          <h2 className="cb-review__title">{basic.title || "Sin título"}</h2>
          <p className="cb-review__sub">{basic.subtitle}</p>
          <div className="cb-review__meta">
            <span>{basic.instructor || "Sin instructor"}</span>
            <span>{MODALITIES.find(m => m.value === basic.modality)?.label}</span>
            {basic.has_certificate && <span>Certificado</span>}
          </div>
        </div>
      </div>

      <div className="cb-review__stats">
        <div className="cb-review__stat">
          <span className="cb-review__stat-val">{sections.length}</span>
          <span className="cb-review__stat-lbl">Módulos</span>
        </div>
        <div className="cb-review__stat">
          <span className="cb-review__stat-val">{totalLessons}</span>
          <span className="cb-review__stat-lbl">Lecciones</span>
        </div>
        <div className="cb-review__stat">
          <span className="cb-review__stat-val">{totalMinutes}</span>
          <span className="cb-review__stat-lbl">Minutos</span>
        </div>
        <div className="cb-review__stat">
          <span className="cb-review__stat-val">{basic.price ? `${basic.price}€` : "Gratis"}</span>
          <span className="cb-review__stat-lbl">Precio</span>
        </div>
      </div>

      {sections.length > 0 && (
        <div className="cb-review__outline">
          {sections.map((s, i) => (
            <div key={i} className="cb-review__section">
              <div className="cb-review__section-title">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke={basic.color} strokeWidth="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
                {s.title || `Módulo ${i + 1}`}
                <span className="cb-review__section-count">{s.lessons.length} lecciones</span>
              </div>
              {s.lessons.map((l, j) => (
                <div key={j} className="cb-review__lesson">
                  <svg width="11" height="11" viewBox="0 0 24 24" fill="currentColor" style={{ color: l.type === "video" ? "#4A6CF7" : l.type === "quiz" ? "#f59e0b" : "#10b981" }}>
                    {l.type === "video"
                      ? <polygon points="5 3 19 12 5 21 5 3"/>
                      : l.type === "quiz"
                      ? <><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" strokeWidth="2"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3" fill="none" stroke="currentColor" strokeWidth="2"/><line x1="12" y1="17" x2="12.01" y2="17" stroke="currentColor" strokeWidth="2"/></>
                      : <><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z" fill="none" stroke="currentColor" strokeWidth="2"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z" fill="none" stroke="currentColor" strokeWidth="2"/></>
                    }
                  </svg>
                  <span>{l.title || "Sin título"}</span>
                  {l.duration > 0 && <span className="cb-review__lesson-dur">{l.duration} min</span>}
                </div>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

/* ---- Main CourseBuilder ---- */
const INIT_BASIC = {
  title: "", subtitle: "", instructor: "", description: "",
  modality: "online", color: "#4A6CF7", price: "", has_certificate: true,
}

function CourseBuilder() {
  const navigate = useNavigate()
  const [step, setStep]       = useState(0)
  const [basic, setBasic]     = useState(INIT_BASIC)
  const [sections, setSections] = useState([])
  const [saving, setSaving]   = useState(false)
  const [error, setError]     = useState("")

  function canNext() {
    if (step === 0) return basic.title.trim() && basic.instructor.trim()
    return true
  }

  async function handlePublish() {
    setSaving(true)
    setError("")
    try {
      const payload = {
        ...basic,
        price: basic.price || 0,
        sections: sections.map(s => ({
          title: s.title,
          lessons: s.lessons.map(l => ({
            title:         l.title,
            type:          l.type,
            duration:      Number(l.duration) || 0,
            bunnyLibraryId: l.bunnyLibraryId || "",
            bunnyVideoId:  l.bunnyVideoId || "",
          })),
        })),
      }
      const res = await api.post("/api/courses/create/", payload)
      navigate(`/cursos/${res.data.id}`)
    } catch (err) {
      setError(err?.response?.data?.error || "Error al publicar el curso. Inténtalo de nuevo.")
      setSaving(false)
    }
  }

  return (
    <div className="cb-page">
      {/* Header */}
      <div className="cb-header">
        <button className="cb-back" onClick={() => (step === 0 ? navigate("/cursos") : setStep(s => s - 1))}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="15 18 9 12 15 6"/></svg>
          {step === 0 ? "Volver a cursos" : "Paso anterior"}
        </button>
        <div>
          <h1 className="cb-header__title">Crear nuevo curso</h1>
          <p className="cb-header__sub">Completa los pasos para publicar tu curso</p>
        </div>
      </div>

      <Steps current={step} />

      {/* Card */}
      <div className="cb-card">
        {step === 0 && <StepBasic data={basic} onChange={setBasic} />}
        {step === 1 && <StepContent sections={sections} onChange={setSections} />}
        {step === 2 && <StepReview basic={basic} sections={sections} />}

        {error && <p className="cb-error">{error}</p>}

        <div className="cb-footer">
          {step > 0 && (
            <button className="cb-btn cb-btn--secondary" onClick={() => setStep(s => s - 1)}>
              Anterior
            </button>
          )}
          <div style={{ flex: 1 }} />
          {step < 2 ? (
            <button
              className="cb-btn cb-btn--primary"
              onClick={() => setStep(s => s + 1)}
              disabled={!canNext()}
            >
              Siguiente
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="9 18 15 12 9 6"/></svg>
            </button>
          ) : (
            <button
              className="cb-btn cb-btn--publish"
              onClick={handlePublish}
              disabled={saving}
              style={{ background: basic.color }}
            >
              {saving ? "Publicando..." : "Publicar curso"}
              {!saving && <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="20 6 9 17 4 12"/></svg>}
            </button>
          )}
        </div>
      </div>
    </div>
  )
}

export default CourseBuilder
