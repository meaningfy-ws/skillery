import type { Request } from '../../generated/types'

export interface Port {
  list: () => Promise<Request[]>
  get: (id: string) => Promise<Request | undefined>
}
