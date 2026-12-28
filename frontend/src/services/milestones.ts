const API_BASE = 'http://localhost:8000'

export interface MilestoneData {
  kind: 'qualification' | 'progress_seminar' | 'teaching_internship' | 'proficiency'
  status: 'approved' | 'pending' | 'waived'
}

export interface Milestone extends MilestoneData {
  enrollment: string
}

export async function fetchMilestones(enrollment: string): Promise<Milestone[]> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/milestones`)
  if (!response.ok) {
    throw new Error('Falha ao buscar marcos')
  }
  return response.json()
}

export async function createMilestone(enrollment: string, data: MilestoneData): Promise<Milestone> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/milestones`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
  if (!response.ok) {
    throw new Error('Falha ao registrar marco')
  }
  return response.json()
}
