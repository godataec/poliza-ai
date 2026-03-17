import { useQuery } from '@tanstack/react-query'
import { getUsers } from '../services/usersService'

export function useUsers(page = 1, pageSize = 20) {
  return useQuery({
    queryKey: ['users', page, pageSize],
    queryFn: () => getUsers(page, pageSize),
  })
}
