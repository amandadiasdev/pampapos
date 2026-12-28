const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export type DeadlineExtensionStatus =
  | 'pending_advisor_opinion'
  | 'pending_coordination_decision'
  | 'granted'
  | 'rejected'

export type DeadlineExtensionDecision = 'granted' | 'rejected'

export interface DeadlineExtension {
  deadline_extension_id: string
  enrollment: string
  justification: string
  advisor_opinion: string
  updated_study_plan: string
  status: DeadlineExtensionStatus
  decision_reason: string
  created_at: string
  decided_at: string | null
}

async function readResponse(response: Response, fallbackMessage: string): Promise<DeadlineExtension> {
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

export async function requestDeadlineExtension(
  enrollment: string,
  justification: string,
  updatedStudyPlan: string,
): Promise<DeadlineExtension> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/deadline-extensions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ justification, updated_study_plan: updatedStudyPlan }),
  })
  return readResponse(response, 'Não foi possível solicitar a prorrogação.')
}

export async function addAdvisorOpinion(
  deadlineExtensionId: string,
  advisorOpinion: string,
): Promise<DeadlineExtension> {
  const response = await fetch(`${API_BASE}/deadline-extensions/${deadlineExtensionId}/advisor-opinion`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ advisor_opinion: advisorOpinion }),
  })
  return readResponse(response, 'Não foi possível registrar o parecer.')
}

export async function listPendingDeadlineExtensions(): Promise<DeadlineExtension[]> {
  const response = await fetch(`${API_BASE}/deadline-extensions/pending`)
  if (!response.ok) throw new Error('Não foi possível carregar as solicitações pendentes.')
  return response.json()
}

export async function decideDeadlineExtension(
  deadlineExtensionId: string,
  decision: DeadlineExtensionDecision,
  decisionReason: string,
): Promise<DeadlineExtension> {
  const response = await fetch(`${API_BASE}/deadline-extensions/${deadlineExtensionId}/decision`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ decision, decision_reason: decisionReason }),
  })
  return readResponse(response, 'Não foi possível registrar a decisão.')
}

export async function listStudentDeadlineExtensions(enrollment: string): Promise<DeadlineExtension[]> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/deadline-extensions`)
  if (!response.ok) throw new Error('Não foi possível carregar as solicitações de prorrogação.')
  return response.json()
}
