// Service for the coordination validation slice (issue #7). Components never
// fetch directly; they call these functions (see frontend.md).

const API_BASE = 'http://localhost:8000'

export interface EligibilityDetail {
  verdict: boolean
  conditions: Record<string, boolean>
}

export interface PendingActivity {
  activityId: string
  type: string
  title: string
  year: number
  hasProof: boolean
  observation: string
  assessments: Record<string, string | number>
  eligibility: EligibilityDetail
}

export type ValidationDecision = 'accepted' | 'rejected'

export interface ValidationResult {
  activityId: string
  status: ValidationDecision
  score: number
}

interface PendingActivityResponse {
  activity_id: string
  type: string
  title: string
  year: number
  has_proof: boolean
  observation: string
  assessments: Record<string, string | number>
  eligibility: EligibilityDetail
}

function toPendingActivity(response: PendingActivityResponse): PendingActivity {
  return {
    activityId: response.activity_id,
    type: response.type,
    title: response.title,
    year: response.year,
    hasProof: response.has_proof,
    observation: response.observation,
    assessments: response.assessments,
    eligibility: response.eligibility,
  }
}

export async function listPendingActivities(): Promise<PendingActivity[]> {
  const response = await fetch(`${API_BASE}/activities/pending`)
  if (!response.ok) throw new Error('Erro ao carregar as atividades pendentes.')
  const data: PendingActivityResponse[] = await response.json()
  return data.map(toPendingActivity)
}

export async function submitValidation(
  activityId: string,
  decision: ValidationDecision,
  justification = '',
): Promise<ValidationResult> {
  const response = await fetch(`${API_BASE}/activities/${activityId}/validation`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ decision, justification }),
  })

  if (!response.ok) {
    let message = 'Erro ao registrar a validação.'
    try {
      const error = await response.json()
      if (error.detail) message = error.detail
    } catch {
      // Keeping the default message when the error body is not JSON.
    }
    throw new Error(message)
  }

  const result = await response.json()
  return { activityId: result.activity_id, status: result.status, score: result.score }
}
