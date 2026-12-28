// Service for the defense eligibility slice (issue #13). Components never
// fetch directly; they call these functions (see frontend.md).

const API_BASE = 'http://localhost:8000'

export interface DefenseEligibilityResult {
  eligible: boolean
  conditions: Record<string, boolean>
}

export async function getDefenseEligibility(enrollment: string): Promise<DefenseEligibilityResult> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/defense-eligibility`)
  if (!response.ok) throw new Error('Erro ao consultar a aptidão à defesa.')
  return response.json()
}
