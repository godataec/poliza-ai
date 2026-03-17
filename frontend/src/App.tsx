import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './features/auth/context/AuthContext'
import ProtectedRoute from './components/shared/ProtectedRoute'
import LoginPage from './features/auth/pages/LoginPage'
import CallbackPage from './features/auth/pages/CallbackPage'
import UsersPage from './features/users/pages/UsersPage'

const USERS_ROLES = ['SUPER_ADMIN', 'ADMIN', 'REGISTER_USER']

function HomePage() {
  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-primary-700 mb-4">SPS-BI</h1>
        <p className="text-gray-600 text-lg">Sistema de Gestión de Pólizas y Siniestros</p>
        <p className="text-gray-400 mt-2">Banco Internacional</p>
      </div>
    </div>
  )
}

function UnauthorizedPage() {
  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-red-500 mb-2">Acceso Denegado</h1>
        <p className="text-gray-500">No tiene permisos para acceder a esta página.</p>
      </div>
    </div>
  )
}

function App() {
  return (
    <AuthProvider>
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/auth/callback" element={<CallbackPage />} />
        <Route path="/unauthorized" element={<UnauthorizedPage />} />

        {/* Protected — any authenticated user */}
        <Route element={<ProtectedRoute />}>
          <Route path="/" element={<HomePage />} />
        </Route>

        {/* Protected — admin roles only */}
        <Route element={<ProtectedRoute allowedRoles={USERS_ROLES} />}>
          <Route path="/users" element={<UsersPage />} />
        </Route>

        {/* Fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AuthProvider>
  )
}

export default App
