const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export type EnrollmentLockStatus = 'pending_coordination_decision' | 'granted' | 'rejected'
export type EnrollmentLockDecision = 'granted' | 'rejected'

export interface EnrollmentLock {
  enrollment_lock_id: string
  enrollment: string
  justification: string
  start_date: string
  end_date: string
  status: EnrollmentLockStatus
  decision_reason: string
  decided_at: string | null
}

async function readResponse(response: Response, fallbackMessage: string): Promise<EnrollmentLock> {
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

export async function requestEnrollmentLock(
  enrollment: string,
  justification: string,
  startDate: string,
  endDate: string,
): Promise<EnrollmentLock> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/enrollment-locks`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ justification, start_date: startDate, end_date: endDate }),
  })
  return readResponse(response, 'Não foi possível solicitar o trancamento.')
}

export async function listPendingEnrollmentLocks(): Promise<EnrollmentLock[]> {
  const response = await fetch(`${API_BASE}/enrollment-locks/pending`)
  if (!response.ok) throw new Error('Não foi possível carregar os trancamentos pendentes.')
  return response.json()
}

export async function listStudentEnrollmentLocks(enrollment: string): Promise<EnrollmentLock[]> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/enrollment-locks`)
  if (!response.ok) throw new Error('Não foi possível carregar os trancamentos.')
  return response.json()
}

export async function decideEnrollmentLock(
  enrollmentLockId: string,
  decision: EnrollmentLockDecision,
  decisionReason: string,
): Promise<EnrollmentLock> {
  const response = await fetch(`${API_BASE}/enrollment-locks/${enrollmentLockId}/decision`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ decision, decision_reason: decisionReason }),
  })
  return readResponse(response, 'Não foi possível registrar a decisão de trancamento.')
}
