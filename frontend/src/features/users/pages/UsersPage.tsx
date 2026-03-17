import { useState } from 'react'
import { useUsers } from '../hooks/useUsers'
import { useUser } from '../hooks/useUser'
import type { User } from '../../../types/auth'

const ROLE_LABELS: Record<string, string> = {
  SUPER_ADMIN: 'Super Admin',
  ADMIN: 'Admin',
  REGISTER_USER: 'Registro',
  VIEW_USER: 'Consulta',
  SINISTER_REGISTER_USER: 'Reg. Siniestros',
  PROVIDER_USER: 'Proveedor',
}

function UserDetail({ openUserId }: { openUserId: string }) {
  const { data: user, isLoading } = useUser(openUserId)
  if (isLoading) return <p className="text-gray-400 text-sm">Cargando...</p>
  if (!user) return null
  return (
    <div className="space-y-2 text-sm">
      <p><span className="font-medium text-gray-600">ID:</span> {user.id}</p>
      <p><span className="font-medium text-gray-600">Email:</span> {user.email}</p>
      <p><span className="font-medium text-gray-600">Nombre:</span> {user.name} {user.lastName}</p>
      <p><span className="font-medium text-gray-600">Rol:</span> {ROLE_LABELS[user.role] ?? user.role}</p>
      <p>
        <span className="font-medium text-gray-600">Estado:</span>{' '}
        <span className={user.isActive ? 'text-green-600' : 'text-red-500'}>
          {user.isActive ? 'Activo' : 'Inactivo'}
        </span>
      </p>
    </div>
  )
}

export default function UsersPage() {
  const [page, setPage] = useState(1)
  const [selected, setSelected] = useState<User | null>(null)
  const { data, isLoading, isError } = useUsers(page)

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <h1 className="text-2xl font-bold text-primary-700 mb-6">Usuarios</h1>

      <div className="flex gap-6">
        {/* Table */}
        <div className="flex-1 bg-white rounded-xl shadow overflow-hidden">
          {isLoading && (
            <p className="p-6 text-gray-400">Cargando usuarios...</p>
          )}
          {isError && (
            <p className="p-6 text-red-500">Error al cargar usuarios.</p>
          )}
          {data && (
            <>
              <table className="w-full text-sm">
                <thead className="bg-gray-100 text-gray-600 uppercase text-xs">
                  <tr>
                    <th className="px-4 py-3 text-left">Nombre</th>
                    <th className="px-4 py-3 text-left">Email</th>
                    <th className="px-4 py-3 text-left">Rol</th>
                    <th className="px-4 py-3 text-left">Estado</th>
                  </tr>
                </thead>
                <tbody>
                  {data.users.map((u) => (
                    <tr
                      key={u.id}
                      onClick={() => setSelected(u)}
                      className={`border-t cursor-pointer hover:bg-primary-50 transition-colors ${
                        selected?.id === u.id ? 'bg-primary-50' : ''
                      }`}
                    >
                      <td className="px-4 py-3">{u.name}</td>
                      <td className="px-4 py-3">{u.email}</td>
                      <td className="px-4 py-3">{ROLE_LABELS[u.role] ?? u.role}</td>
                      <td className="px-4 py-3">
                        <span
                          className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                            u.isActive
                              ? 'bg-green-100 text-green-700'
                              : 'bg-red-100 text-red-600'
                          }`}
                        >
                          {u.isActive ? 'Activo' : 'Inactivo'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {/* Pagination */}
              <div className="flex items-center justify-between px-4 py-3 border-t text-sm text-gray-600">
                <span>
                  {data.total} usuario{data.total !== 1 ? 's' : ''} en total
                </span>
                <div className="flex gap-2">
                  <button
                    disabled={page === 1}
                    onClick={() => setPage((p) => p - 1)}
                    className="px-3 py-1 rounded border disabled:opacity-40 hover:bg-gray-100"
                  >
                    ← Anterior
                  </button>
                  <span className="px-2 py-1">Página {page}</span>
                  <button
                    disabled={page * data.page_size >= data.total}
                    onClick={() => setPage((p) => p + 1)}
                    className="px-3 py-1 rounded border disabled:opacity-40 hover:bg-gray-100"
                  >
                    Siguiente →
                  </button>
                </div>
              </div>
            </>
          )}
        </div>

        {/* Detail panel */}
        {selected && (
          <div className="w-72 bg-white rounded-xl shadow p-5">
            <div className="flex items-center justify-between mb-4">
              <h2 className="font-semibold text-gray-700">Detalle</h2>
              <button
                onClick={() => setSelected(null)}
                className="text-gray-400 hover:text-gray-600 text-lg leading-none"
              >
                ×
              </button>
            </div>
            <UserDetail openUserId={selected.openUserId} />
          </div>
        )}
      </div>
    </div>
  )
}
