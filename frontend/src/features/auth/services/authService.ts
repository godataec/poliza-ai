import api from '../../../services/api'
import type { User } from '../../../types/auth'

export async function getMe(): Promise<User> {
  const { data } = await api.get('/auth/me')
  return {
    id: data.id,
    openUserId: data.open_user_id,
    email: data.email,
    name: data.name,
    lastName: data.last_name,
    role: data.role,
    isActive: data.is_active,
  }
}

export async function logout(): Promise<{ logout_url: string }> {
  const { data } = await api.post('/auth/logout')
  return data
}
