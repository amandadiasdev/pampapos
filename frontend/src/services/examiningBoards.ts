const API_BASE = 'http://localhost:8000'

export interface BoardMemberData {
  name: string
  institution: string
  is_external: boolean
  has_doctorate: boolean
}

export interface ExaminingBoardData {
  kind: 'qualification' | 'defense'
  chair_advisor_id: string
  members: BoardMemberData[]
}

export interface ExaminingBoard extends ExaminingBoardData {
  examining_board_id: string
  enrollment: string
  created_at: string
}

export async function fetchExaminingBoards(enrollment: string): Promise<ExaminingBoard[]> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/examining-boards`)
  if (!response.ok) {
    throw new Error('Falha ao buscar bancas examinadoras')
  }
  return response.json()
}

export async function createExaminingBoard(enrollment: string, data: ExaminingBoardData): Promise<ExaminingBoard> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/examining-boards`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || 'Falha ao registrar banca examinadora')
  }
  return response.json()
}
