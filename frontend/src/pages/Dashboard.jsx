import { useState, useEffect } from "react"
import { useUser } from "../context/UserContext"
import api from "../api"
import "./Dashboard.css"

/* ---- Mini Calendar ---- */
const DAYS = ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"]
const MONTHS = [
  "Enero","Febrero","Marzo","Abril","Mayo","Junio",
  "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"
]

function getCalendarGrid(year, month) {
  // month: 0-indexed
  const firstDay = new Date(year, month, 1).getDay() // 0=Sun
  const totalDays = new Date(year, month + 1, 0).getDate()
  // Shift so week starts Monday (0=Mon)
  const startOffset = (firstDay + 6) % 7
  const cells = []
  for (let i = 0; i < startOffset; i++) cells.push(null)
  for (let d = 1; d <= totalDays; d++) cells.push(d)
  return cells
}

function Calendar() {
  const today = new Date()
  const [cur, setCur] = useState({ year: today.getFullYear(), month: today.getMonth() })

  const prev = () => {
    setCur(c => {
      const m = c.month - 1
      return m < 0 ? { year: c.year - 1, month: 11 } : { year: c.year, month: m }
    })
  }
  const next = () => {
    setCur(c => {
      const m = c.month + 1
      return m > 11 ? { year: c.year + 1, month: 0 } : { year: c.year, month: m }
    })
  }

  const cells = getCalendarGrid(cur.year, cur.month)
  const isToday = (d) =>
    d === today.getDate() && cur.month === today.getMonth() && cur.year === today.getFullYear()

  // Pad cells to complete last row
  while (cells.length % 7 !== 0) cells.push(null)

  const weeks = []
  for (let i = 0; i < cells.length; i += 7) weeks.push(cells.slice(i, i + 7))

  return (
    <div className="calendar">
      <div className="calendar__header">
        <button className="cal-nav" onClick={prev}>&#8249;</button>
        <span className="calendar__title">{MONTHS[cur.month]} {cur.year}</span>
        <button className="cal-nav" onClick={next}>&#8250;</button>
      </div>

      <table className="calendar__table">
        <thead>
          <tr>
            {DAYS.map(d => <th key={d}>{d}</th>)}
          </tr>
        </thead>
        <tbody>
          {weeks.map((week, wi) => (
            <tr key={wi}>
              {week.map((day, di) => (
                <td
                  key={di}
                  className={[
                    "cal-day",
                    day === null ? "cal-day--empty" : "",
                    isToday(day) ? "cal-day--today" : "",
                  ].join(" ")}
                >
                  {day}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

/* ---- Dashboard ---- */
function Dashboard() {
  const { user } = useUser()
  const username = user?.profile?.full_name || user?.username || "…"
  const [courses, setCourses] = useState([])

  useEffect(() => {
    api.get("/api/courses/").then(res => setCourses(res.data)).catch(() => {})
  }, [])

  const inProgress = courses.filter(c => c.progress > 0 && c.progress < 100).length
  const completed  = courses.filter(c => c.progress === 100).length

  const stats = [
    {
      label: "Cursos por completar",
      sub: "Continúa donde lo dejaste.",
      value: inProgress,
      color: "#4A6CF7",
      bg: "#EEF1FD",
      icon: (
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#4A6CF7" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
          <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
        </svg>
      ),
    },
    {
      label: "Cursos completados",
      sub: "Descarga tus diplomas oficiales.",
      value: completed,
      color: "#22c55e",
      bg: "#DCFCE7",
      icon: (
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#22c55e" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
          <polyline points="22 4 12 14.01 9 11.01"/>
        </svg>
      ),
    },
  ]

  const announcements = [] // vacío por ahora

  return (
    <div className="dashboard">
      {/* Header */}
      <div className="dashboard__header">
        <div className="dashboard__header-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#4A6CF7" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/>
            <rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>
          </svg>
        </div>
        <div>
          <h1 className="dashboard__title">Hola, {username}</h1>
          <p className="dashboard__sub">Panel de control</p>
        </div>
      </div>

      {/* Stat cards */}
      <div className="dashboard__stats">
        {stats.map(s => (
          <div className="stat-card" key={s.label}>
            <div className="stat-card__icon" style={{ background: s.bg }}>
              {s.icon}
            </div>
            <div className="stat-card__body">
              <p className="stat-card__label">{s.label}</p>
              <p className="stat-card__sub">{s.sub}</p>
            </div>
            <span className="stat-card__value" style={{ color: s.color }}>{s.value}</span>
          </div>
        ))}
      </div>

      {/* Bottom row */}
      <div className="dashboard__bottom">
        {/* Calendar */}
        <div className="card dashboard__calendar-card">
          <div className="card__header">
            <span className="card__header-icon" style={{ color: "#4A6CF7" }}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="4" width="18" height="18" rx="2" ry="2"/>
                <line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/>
                <line x1="3" y1="10" x2="21" y2="10"/>
              </svg>
            </span>
            <h2 className="card__title">Planificación Académica</h2>
          </div>
          <Calendar />
        </div>

        {/* Bulletin board */}
        <div className="card dashboard__bulletin">
          <div className="card__header">
            <span className="card__header-icon" style={{ color: "#22c55e" }}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M22 17H2a3 3 0 0 0 3-3V9a7 7 0 0 1 14 0v5a3 3 0 0 0 3 3zm-8.27 4a2 2 0 0 1-3.46 0"/>
              </svg>
            </span>
            <h2 className="card__title">Tablón de Anuncios</h2>
          </div>

          {announcements.length === 0 ? (
            <div className="bulletin__empty">
              <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#D1D5DB" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M22 17H2a3 3 0 0 0 3-3V9a7 7 0 0 1 14 0v5a3 3 0 0 0 3 3zm-8.27 4a2 2 0 0 1-3.46 0"/>
              </svg>
              <p>No hay nuevos comunicados por ahora.</p>
            </div>
          ) : (
            <ul className="bulletin__list">
              {announcements.map((a, i) => (
                <li key={i} className="bulletin__item">
                  <p className="bulletin__item-title">{a.title}</p>
                  <p className="bulletin__item-date">{a.date}</p>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  )
}

export default Dashboard
