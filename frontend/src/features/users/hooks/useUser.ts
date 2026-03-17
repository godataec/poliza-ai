import { useQuery } from '@tanstack/react-query'
import { getUser } from '../services/usersService'

export function useUser(openUserId: string) {
  return useQuery({
    queryKey: ['user', openUserId],
    queryFn: () => getUser(openUserId),
    enabled: !!openUserId,
  })
}
