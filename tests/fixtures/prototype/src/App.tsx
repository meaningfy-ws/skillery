import { useEffect, useState } from 'react'
import { requests } from './generated/domains'
import type { Request } from './generated/types'

function RequestList({ onOpen }: { onOpen: (id: string) => void }) {
  const [rows, setRows] = useState<Request[]>([])
  useEffect(() => {
    void requests.list().then(setRows)
  }, [])

  return (
    <>
      <h1>Requests</h1>
      <ul>
        {rows.map((row) => (
          <li key={row.id}>
            <button type="button" onClick={() => { onOpen(row.id) }}>{row.title}</button>
          </li>
        ))}
      </ul>
    </>
  )
}

function RequestDetail({ id, onBack }: { id: string; onBack: () => void }) {
  const [row, setRow] = useState<Request>()
  useEffect(() => {
    void requests.get(id).then(setRow)
  }, [id])

  return (
    <>
      <button type="button" onClick={onBack}>Back to requests</button>
      {row && (
        <>
          <h1>{row.title}</h1>
          <dl>
            <dt>Status</dt>
            <dd>{row.status}</dd>
            <dt>Raised on</dt>
            <dd>{row.raised_on}</dd>
            <dt>Cost</dt>
            <dd>{row.cost}</dd>
          </dl>
        </>
      )}
    </>
  )
}

export function App() {
  const [open, setOpen] = useState<string>()

  return (
    <main>
      {open === undefined
        ? <RequestList onOpen={setOpen} />
        : <RequestDetail id={open} onBack={() => { setOpen(undefined) }} />}
    </main>
  )
}
