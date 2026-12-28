const API_BASE = 'http://localhost:8000'

export interface FinalVersionData {
  proof_path: string
}

export interface FinalVersion extends FinalVersionData {
  final_version_id: string
  enrollment: string
  delivered_at: string
  status: string
}

export async function fetchFinalVersion(enrollment: string): Promise<FinalVersion> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/final-version`)
  if (!response.ok) {
    if (response.status === 404) {
      throw new Error('NOT_FOUND')
    }
    throw new Error('Falha ao buscar versão final')
  }
  return response.json()
}

export async function createFinalVersion(enrollment: string, data: FinalVersionData): Promise<FinalVersion> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/final-version`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || 'Falha ao registrar versão final')
  }
  return response.json()
}
