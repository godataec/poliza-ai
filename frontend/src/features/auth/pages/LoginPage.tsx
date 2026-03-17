export default function LoginPage() {
  const handleLogin = () => {
    // Must hit the backend directly (not via Vite proxy) so the PKCE session
    // cookie set during /login is present when /callback is called on the same origin.
    window.location.href = 'http://localhost:8000/api/v1/auth/login'
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="bg-white rounded-2xl shadow-lg p-10 w-full max-w-md text-center">
        <h1 className="text-3xl font-bold text-primary-700 mb-2">SPS-BI</h1>
        <p className="text-gray-600 mb-1">Sistema de Gestión de Pólizas y Siniestros</p>
        <p className="text-gray-400 text-sm mb-8">Banco Internacional</p>

        <button
          onClick={handleLogin}
          className="w-full flex items-center justify-center gap-3 bg-primary-600 hover:bg-primary-700 text-white font-semibold py-3 px-6 rounded-lg transition-colors"
        >
          <svg className="w-5 h-5" viewBox="0 0 21 21" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect x="1" y="1" width="9" height="9" fill="#F25022" />
            <rect x="11" y="1" width="9" height="9" fill="#7FBA00" />
            <rect x="1" y="11" width="9" height="9" fill="#00A4EF" />
            <rect x="11" y="11" width="9" height="9" fill="#FFB900" />
          </svg>
          Iniciar Sesión con Microsoft
        </button>
      </div>
    </div>
  )
}
