import EmptyPage from "../components/EmptyPage"

const icon = (
  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
    <circle cx="12" cy="7" r="4"/>
  </svg>
)

function Profile() {
  return <EmptyPage title="Mi Perfil" subtitle="Gestiona tu información y preferencias." icon={icon} />
}

export default Profile
