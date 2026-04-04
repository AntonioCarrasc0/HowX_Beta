import { useState, useEffect } from "react"
import api from "../api"
import "./Schedule.css"

const DAYS   = ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"]
const MONTHS = ["Enero","Febrero","Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]

const EVENT_TYPES = [
  { value: "class",    label: "Clase",    color: "#4A6CF7" },
  { value: "tutoring", label: "Tutoría",  color: "#10b981" },
  { value: "quiz",     label: "Quiz",     color: "#f59e0b" },
  { value: "delivery", label: "Entrega",  color: "#ef4444" },
  { value: "other",    label: "Otro",     color: "#8b5cf6" },
]

function getTypeColor(type) {
  return EVENT_TYPES.find(t => t.value === type)?.color || "#4A6CF7"
}

function getCalendarGrid(year, month) {
  const firstDay  = new Date(year, month, 1).getDay()
  const totalDays = new Date(year, month + 1, 0).getDate()
  const startOffset = (firstDay + 6) % 7
  const cells = []
  for (let i = 0; i < startOffset; i++) cells.push({ day: null, current: false })
  for (let d = 1; d <= totalDays; d++) cells.push({ day: d, current: true })
  while (cells.length % 7 !== 0) cells.push({ day: null, current: false })
  return cells
}

function pad(n) { return String(n).padStart(2, "0") }
function dateKey(year, month, day) {
  return `${year}-${pad(month + 1)}-${pad(day)}`
}

/* ---- Event Pill ---- */
function EventPill({ event, onDelete }) {
  const color = event.color || getTypeColor(event.event_type)
  return (
    <span
      className="sch-cal__event"
      style={{ background: color + "22", color, borderLeft: `3px solid ${color}` }}
      title={event.title}
    >
      {event.title}
      <button
        className="sch-cal__event-del"
        onClick={e => { e.stopPropagation(); onDelete(event.id) }}
        title="Eliminar"
      >×</button>
    </span>
  )
}

/* ---- Modal ---- */
const EMPTY_FORM = { title: "", date: "", time: "", event_type: "class", description: "" }

function EventModal({ initialDate, onClose, onSave, saving }) {
  const [form, setForm] = useState({ ...EMPTY_FORM, date: initialDate || "" })
  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))
  const selectedType = EVENT_TYPES.find(t => t.value === form.event_type)

  function handleSubmit(e) {
    e.preventDefault()
    if (!form.title.trim() || !form.date) return
    onSave(form)
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal__header">
          <h2 className="modal__title">Nuevo evento</h2>
          <button className="modal__close" onClick={onClose}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
          </button>
        </div>

        <form className="modal__form" onSubmit={handleSubmit}>
          {/* Tipo */}
          <div className="modal__field">
            <label className="modal__label">Tipo de evento</label>
            <div className="modal__type-grid">
              {EVENT_TYPES.map(t => (
                <button
                  key={t.value}
                  type="button"
                  className={"modal__type-btn" + (form.event_type === t.value ? " modal__type-btn--active" : "")}
                  style={form.event_type === t.value ? { background: t.color + "18", borderColor: t.color, color: t.color } : {}}
                  onClick={() => set("event_type", t.value)}
                >
                  {t.label}
                </button>
              ))}
            </div>
          </div>

          {/* Título */}
          <div className="modal__field">
            <label className="modal__label">Título *</label>
            <input
              className="modal__input"
              placeholder={`Ej: ${selectedType?.label} de Matemáticas`}
              value={form.title}
              onChange={e => set("title", e.target.value)}
              required
              autoFocus
            />
          </div>

          {/* Fecha + Hora */}
          <div className="modal__row">
            <div className="modal__field">
              <label className="modal__label">Fecha *</label>
              <input
                className="modal__input"
                type="date"
                value={form.date}
                onChange={e => set("date", e.target.value)}
                required
              />
            </div>
            <div className="modal__field">
              <label className="modal__label">Hora (opcional)</label>
              <input
                className="modal__input"
                type="time"
                value={form.time}
                onChange={e => set("time", e.target.value)}
              />
            </div>
          </div>

          {/* Descripción */}
          <div className="modal__field">
            <label className="modal__label">Descripción (opcional)</label>
            <textarea
              className="modal__input modal__textarea"
              placeholder="Notas adicionales..."
              value={form.description}
              onChange={e => set("description", e.target.value)}
              rows={3}
            />
          </div>

          <div className="modal__actions">
            <button type="button" className="modal__btn modal__btn--cancel" onClick={onClose}>
              Cancelar
            </button>
            <button
              type="submit"
              className="modal__btn modal__btn--save"
              style={{ background: selectedType?.color }}
              disabled={saving}
            >
              {saving ? "Guardando..." : "Añadir evento"}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

/* ---- Schedule ---- */
function Schedule() {
  const today = new Date()
  const [cur, setCur] = useState({ year: today.getFullYear(), month: today.getMonth() })
  const [events, setEvents]         = useState([])
  const [showModal, setShowModal]   = useState(false)
  const [clickedDate, setClickedDate] = useState("")
  const [saving, setSaving]         = useState(false)

  useEffect(() => {
    api.get("/api/courses/schedule/").then(res => setEvents(res.data)).catch(() => {})
  }, [])

  const prev = () => setCur(c => c.month === 0  ? { year: c.year - 1, month: 11 } : { year: c.year, month: c.month - 1 })
  const next = () => setCur(c => c.month === 11 ? { year: c.year + 1, month: 0  } : { year: c.year, month: c.month + 1 })

  // Group events by YYYY-MM-DD
  const eventsByDate = {}
  events.forEach(ev => {
    if (!eventsByDate[ev.date]) eventsByDate[ev.date] = []
    eventsByDate[ev.date].push(ev)
  })

  const cells = getCalendarGrid(cur.year, cur.month)
  const weeks = []
  for (let i = 0; i < cells.length; i += 7) weeks.push(cells.slice(i, i + 7))

  const isToday = (day) =>
    day !== null &&
    day === today.getDate() &&
    cur.month === today.getMonth() &&
    cur.year  === today.getFullYear()

  function openModal(day) {
    const date = day ? dateKey(cur.year, cur.month, day) : ""
    setClickedDate(date)
    setShowModal(true)
  }

  async function handleSave(form) {
    setSaving(true)
    try {
      const payload = {
        title:       form.title,
        date:        form.date,
        event_type:  form.event_type,
        description: form.description,
        ...(form.time ? { time: form.time } : {}),
      }
      const res = await api.post("/api/courses/schedule/", payload)
      setEvents(prev => [...prev, res.data])
      setShowModal(false)
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(id) {
    await api.delete(`/api/courses/schedule/${id}/`)
    setEvents(prev => prev.filter(e => e.id !== id))
  }

  return (
    <div className="schedule">
      {/* Header */}
      <div className="schedule__header">
        <div className="schedule__header-icon">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <rect x="3" y="4" width="18" height="18" rx="2" ry="2"/>
            <line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/>
            <line x1="3" y1="10" x2="21" y2="10"/>
          </svg>
        </div>
        <div style={{ flex: 1 }}>
          <h1 className="schedule__title">Planificación Académica</h1>
          <p className="schedule__sub">Visualiza y gestiona tus clases, tutorías y entregas</p>
        </div>
        <button className="schedule__add-btn" onClick={() => openModal(null)}>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          Añadir evento
        </button>
      </div>

      {/* Legend */}
      <div className="schedule__legend">
        {EVENT_TYPES.map(t => (
          <span key={t.value} className="legend-item">
            <span className="legend-dot" style={{ background: t.color }} />
            {t.label}
          </span>
        ))}
      </div>

      {/* Calendar card */}
      <div className="schedule__card">
        <div className="sch-cal__nav">
          <button className="sch-cal__arrow" onClick={prev}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="15 18 9 12 15 6"/></svg>
          </button>
          <span className="sch-cal__month">{MONTHS[cur.month]} {cur.year}</span>
          <button className="sch-cal__arrow" onClick={next}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="9 18 15 12 9 6"/></svg>
          </button>
        </div>

        <div className="sch-cal__grid">
          {DAYS.map(d => (
            <div key={d} className="sch-cal__day-header">{d}</div>
          ))}

          {weeks.flatMap((week, wi) =>
            week.map((cell, di) => {
              const key    = cell.day ? dateKey(cur.year, cur.month, cell.day) : null
              const dayEvs = key ? (eventsByDate[key] || []) : []
              return (
                <div
                  key={`${wi}-${di}`}
                  className={[
                    "sch-cal__cell",
                    !cell.current        ? "sch-cal__cell--faded"  : "",
                    isToday(cell.day)    ? "sch-cal__cell--today"  : "",
                    cell.current && cell.day ? "sch-cal__cell--clickable" : "",
                  ].join(" ")}
                  onClick={() => cell.current && cell.day && openModal(cell.day)}
                >
                  {cell.day !== null && (
                    <>
                      <span className="sch-cal__cell-num">{cell.day}</span>
                      <div className="sch-cal__events" onClick={e => e.stopPropagation()}>
                        {dayEvs.map(ev => (
                          <EventPill key={ev.id} event={ev} onDelete={handleDelete} />
                        ))}
                      </div>
                    </>
                  )}
                </div>
              )
            })
          )}
        </div>
      </div>

      {showModal && (
        <EventModal
          initialDate={clickedDate}
          onClose={() => setShowModal(false)}
          onSave={handleSave}
          saving={saving}
        />
      )}
    </div>
  )
}

export default Schedule
