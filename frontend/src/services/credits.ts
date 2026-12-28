const API_BASE = 'http://localhost:8000'

export interface CreditIn {
  source: string
  group: string | null
  amount: number
}

export interface CreditSummary {
  total: number
  from_courses: number
  by_group: Record<string, number>
  policy: {
    min_total: number
    min_from_courses: number
    min_per_group: Record<string, number>
  }
}

export async function addCredit(enrollment: string, credit: CreditIn): Promise<CreditIn> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/credits`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(credit),
  })
  if (!response.ok) throw new Error('Erro ao registrar crédito.')
  return response.json()
}

export async function getCredits(enrollment: string): Promise<CreditSummary> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/credits`)
  if (!response.ok) throw new Error('Erro ao carregar créditos.')
  return response.json()
}
