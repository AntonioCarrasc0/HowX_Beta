import "./EmptyPage.css"

function EmptyPage({ title, subtitle, icon }) {
  return (
    <div className="empty-page">
      <div className="empty-page__header">
        <div className="empty-page__header-icon">{icon}</div>
        <div>
          <h1 className="empty-page__title">{title}</h1>
          {subtitle && <p className="empty-page__sub">{subtitle}</p>}
        </div>
      </div>

      <div className="card empty-page__placeholder">
        <div className="empty-page__coming">
          <svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#D1D5DB" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="10"/>
            <line x1="12" y1="8" x2="12" y2="12"/>
            <line x1="12" y1="16" x2="12.01" y2="16"/>
          </svg>
          <p>Esta sección está en construcción.</p>
          <span>Vuelve pronto para ver el contenido.</span>
        </div>
      </div>
    </div>
  )
}

export default EmptyPage
