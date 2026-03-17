import api from '../../../services/api'
import type { User } from '../../../types/auth'

export interface UserListResponse {
  users: User[]
  total: number
  page: number
  page_size: number
}

function mapUser(data: Record<string, unknown>): User {
  return {
    id: data.id as string,
    openUserId: data.open_user_id as string,
    email: data.email as string,
    name: data.name as string,
    lastName: data.last_name as string | undefined,
    role: data.role as string,
    isActive: data.is_active as boolean,
  }
}

export async function getUsers(page = 1, pageSize = 20): Promise<UserListResponse> {
  const { data } = await api.get('/users', { params: { page, page_size: pageSize } })
  return {
    users: (data.users as Record<string, unknown>[]).map(mapUser),
    total: data.total,
    page: data.page,
    page_size: data.page_size,
  }
}

export async function getUser(openUserId: string): Promise<User> {
  const { data } = await api.get(`/users/${openUserId}`)
  return mapUser(data as Record<string, unknown>)
}
