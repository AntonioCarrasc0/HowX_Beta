import { useState } from "react"
import "./Schedule.css"

const DAYS   = ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"]
const MONTHS = ["Enero","Febrero","Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]

function getCalendarGrid(year, month) {
  const firstDay  = new Date(year, month, 1).getDay()        // 0 = Dom
  const totalDays = new Date(year, month + 1, 0).getDate()
  const startOffset = (firstDay + 6) % 7                     // shift a lunes
  const cells = []
  for (let i = 0; i < startOffset; i++) cells.push({ day: null, current: false })
  for (let d = 1; d <= totalDays; d++) cells.push({ day: d, current: true })
  // Rellenar al final para completar la cuadrícula
  while (cells.length % 7 !== 0) cells.push({ day: null, current: false })
  return cells
}

// Placeholder de eventos — sustituir por datos reales de la API
const MOCK_EVENTS = {
  "2026-3-10": [{ id: 1, title: "Tutoría UX", color: "#4A6CF7" }],
  "2026-3-15": [{ id: 2, title: "Quiz Python", color: "#f59e0b" }],
  "2026-3-22": [{ id: 3, title: "Entrega proyecto", color: "#10b981" }],
}

function eventKey(year, month, day) {
  return `${year}-${month + 1}-${day}`
}

function Schedule() {
  const today = new Date()
  const [cur, setCur] = useState({ year: today.getFullYear(), month: today.getMonth() })

  const prev = () => setCur(c => c.month === 0  ? { year: c.year - 1, month: 11 } : { year: c.year, month: c.month - 1 })
  const next = () => setCur(c => c.month === 11 ? { year: c.year + 1, month: 0  } : { year: c.year, month: c.month + 1 })

  const cells = getCalendarGrid(cur.year, cur.month)
  const weeks = []
  for (let i = 0; i < cells.length; i += 7) weeks.push(cells.slice(i, i + 7))

  const isToday = (day) =>
    day !== null &&
    day === today.getDate() &&
    cur.month === today.getMonth() &&
    cur.year  === today.getFullYear()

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
        <div>
          <h1 className="schedule__title">Planificación Académica</h1>
          <p className="schedule__sub">Visualiza tus sesiones y tutorías agendadas</p>
        </div>
      </div>

      {/* Calendar card */}
      <div className="schedule__card">
        {/* Month nav */}
        <div className="sch-cal__nav">
          <button className="sch-cal__arrow" onClick={prev}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="15 18 9 12 15 6"/></svg>
          </button>
          <span className="sch-cal__month">{MONTHS[cur.month]} {cur.year}</span>
          <button className="sch-cal__arrow" onClick={next}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="9 18 15 12 9 6"/></svg>
          </button>
        </div>

        {/* Grid */}
        <div className="sch-cal__grid">
          {/* Day headers */}
          {DAYS.map(d => (
            <div key={d} className="sch-cal__day-header">{d}</div>
          ))}

          {/* Cells */}
          {weeks.flatMap((week, wi) =>
            week.map((cell, di) => {
              const events = cell.day ? (MOCK_EVENTS[eventKey(cur.year, cur.month, cell.day)] || []) : []
              return (
                <div
                  key={`${wi}-${di}`}
                  className={[
                    "sch-cal__cell",
                    !cell.current ? "sch-cal__cell--faded" : "",
                    isToday(cell.day) ? "sch-cal__cell--today" : "",
                  ].join(" ")}
                >
                  {cell.day !== null && (
                    <>
                      <span className="sch-cal__cell-num">{cell.day}</span>
                      <div className="sch-cal__events">
                        {events.map(ev => (
                          <span key={ev.id} className="sch-cal__event" style={{ background: ev.color + "22", color: ev.color, borderLeft: `3px solid ${ev.color}` }}>
                            {ev.title}
                          </span>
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
    </div>
  )
}

export default Schedule
