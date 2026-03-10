import { Routes, Route } from 'react-router-dom'

function HomePage() {
  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-primary-700 mb-4">
          SPS-BI
        </h1>
        <p className="text-gray-600 text-lg">
          Sistema de Gestión de Pólizas y Siniestros
        </p>
        <p className="text-gray-400 mt-2">Banco Internacional</p>
      </div>
    </div>
  )
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
    </Routes>
  )
}

export default App
