import { adapter } from '../../adapter'
import rows from '../../generated/requests.json'
import type { Port } from './port'

export const mock = adapter<Port>()({
  list: () => Promise.resolve(rows),
  get: (id: string) => Promise.resolve(rows.find((row) => row.id === id)),
})
