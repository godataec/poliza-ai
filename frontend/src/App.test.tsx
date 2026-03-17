import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from './App'

/**
 * T0.5 — Frontend en http://localhost:5173 carga la app React.
 * Criterio: página principal renderiza sin errores de consola.
 */
const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: false } },
})

test('renders SPS-BI homepage (T0.5)', () => {
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <App />
      </MemoryRouter>
    </QueryClientProvider>,
  )

  expect(screen.getByText('SPS-BI')).toBeInTheDocument()
  expect(screen.getByText('Sistema de Gestión de Pólizas y Siniestros')).toBeInTheDocument()
  expect(screen.getByText('Banco Internacional')).toBeInTheDocument()
})
