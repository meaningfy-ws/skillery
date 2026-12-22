import { adapter } from '../../adapter'
import type { Request } from '../../generated/types'
import { getJson } from '../../http'
import type { Port } from './port'

export const live = adapter<Port>()({
  list: () => getJson<Request[]>('/requests'),
  get: (id: string) => getJson<Request>(`/requests/${encodeURIComponent(id)}`),
})
