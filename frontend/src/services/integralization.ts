const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface ChecklistItem {
  name: string
  label: string
  status: 'fulfilled' | 'pending'
}

export interface ChecklistResponse {
  student_id: string
  items: ChecklistItem[]
}

export async function getChecklist(enrollment: string): Promise<ChecklistResponse> {
  const response = await fetch(`${API_URL}/students/${enrollment}/checklist`)

  if (!response.ok) {
    let message = 'Erro ao carregar checklist.'
    try {
      const error = await response.json()
      if (error.detail) {
        message = error.detail
      }
    } catch {
      message = `Erro ao carregar checklist: ${response.statusText}`
    }
    throw new Error(message)
  }

  return response.json()
}
