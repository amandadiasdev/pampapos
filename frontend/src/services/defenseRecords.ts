const API_BASE = 'http://localhost:8000'

export interface DefenseRecordData {
  examining_board_id: string
  scheduled_date: string
  result: 'approved' | 'not_approved'
}

export interface DefenseRecord extends DefenseRecordData {
  defense_record_id: string
  enrollment: string
  recorded_at: string
}

export async function fetchDefenseRecords(enrollment: string): Promise<DefenseRecord[]> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/defense-records`)
  if (!response.ok) {
    throw new Error('Falha ao buscar registros de defesa')
  }
  return response.json()
}

export async function createDefenseRecord(enrollment: string, data: DefenseRecordData): Promise<DefenseRecord> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/defense-records`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || 'Falha ao registrar defesa')
  }
  return response.json()
}
