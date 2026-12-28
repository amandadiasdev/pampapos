const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export type LeaveStatus = 'pending_coordination_decision' | 'granted' | 'rejected'
export type LeaveDecision = 'granted' | 'rejected'

export interface Leave {
  leave_id: string
  enrollment: string
  justification: string
  start_date: string
  end_date: string
  status: LeaveStatus
  counts_against_deadline: boolean
  decision_reason: string
  decided_at: string | null
  discountable_days: number
}

async function readResponse(response: Response, fallbackMessage: string): Promise<Leave> {
  if (!response.ok) {
    let message = fallbackMessage
    try {
      const error = (await response.json()) as { detail?: string }
      message = error.detail || message
    } catch {
      // Keep the fallback when the API does not return JSON.
    }
    throw new Error(message)
  }
  return response.json()
}

export async function requestLeave(
  enrollment: string,
  justification: string,
  startDate: string,
  endDate: string,
): Promise<Leave> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/leaves`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ justification, start_date: startDate, end_date: endDate }),
  })
  return readResponse(response, 'Não foi possível solicitar a licença.')
}

export async function listPendingLeaves(): Promise<Leave[]> {
  const response = await fetch(`${API_BASE}/leaves/pending`)
  if (!response.ok) throw new Error('Não foi possível carregar as licenças pendentes.')
  return response.json()
}

export async function listStudentLeaves(enrollment: string): Promise<Leave[]> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/leaves`)
  if (!response.ok) throw new Error('Não foi possível carregar as licenças.')
  return response.json()
}

export async function decideLeave(
  leaveId: string,
  decision: LeaveDecision,
  countsAgainstDeadline: boolean,
  decisionReason: string,
): Promise<Leave> {
  const response = await fetch(`${API_BASE}/leaves/${leaveId}/decision`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      decision,
      counts_against_deadline: countsAgainstDeadline,
      decision_reason: decisionReason,
    }),
  })
  return readResponse(response, 'Não foi possível registrar a decisão de licença.')
}
