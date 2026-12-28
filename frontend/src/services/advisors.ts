const API_BASE = 'http://localhost:8000'

export interface Advisor {
  advisor_id: string
  name: string
  email: string
}

async function readError(response: Response, fallback: string): Promise<string> {
  try {
    const error = await response.json()
    return error.detail || fallback
  } catch {
    return fallback
  }
}

export async function fetchAdvisors(): Promise<Advisor[]> {
  const response = await fetch(`${API_BASE}/advisors`)

  if (!response.ok) {
    const message = await readError(response, 'Erro ao carregar orientadores.')
    throw new Error(message)
  }

  return response.json()
}

export async function createAdvisor(name: string, email: string): Promise<Advisor> {
  const response = await fetch(`${API_BASE}/advisors`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, email }),
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao cadastrar orientador.')
    throw new Error(message)
  }

  return response.json()
}

export async function updateAdvisor(advisorId: string, name: string, email: string): Promise<Advisor> {
  const response = await fetch(`${API_BASE}/advisors/${advisorId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, email }),
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao atualizar orientador.')
    throw new Error(message)
  }

  return response.json()
}

export interface AdvisorDashboardAdvisee {
  student_id: string
  name: string
  registered_situation: string
  inferred_situation: string
  secondary_states: string[]
  priority: number
  next_action_url: string
  reasons: { code: string; message: string; target_url: string }[]
}

export interface AdvisorDashboard {
  advisor_id: string
  advisees: AdvisorDashboardAdvisee[]
}

export async function fetchAdvisorDashboard(advisorId: string): Promise<AdvisorDashboard> {
  const response = await fetch(`${API_BASE}/advisors/${advisorId}/dashboard`, {
    headers: {
      'X-Actor-Id': advisorId,
      'X-Role': 'advisor'
    }
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao carregar dashboard do orientador.')
    throw new Error(message)
  }

  return response.json()
}
