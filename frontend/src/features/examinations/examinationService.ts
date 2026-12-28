import type {
  BoardMember,
  BoardValidationResult,
  EligibilityResult,
  ExaminationKind,
  ExaminationResult,
  ExaminationSchedule,
  StudentExaminationSummary,
  ExaminingBoard,
  FinalVersion,
} from './examinationTypes'

const API_BASE = 'http://localhost:8000'
const advisorHeaders = { 'X-Actor-Role': 'advisor' }
const coordinationHeaders = { 'X-Actor-Role': 'coordinator' }

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error((body as { detail?: string }).detail ?? `Erro ${res.status}`)
  }
  return res.json() as Promise<T>
}

export async function fetchExaminationSchedules(kind: ExaminationKind): Promise<ExaminationSchedule[]> {
  const res = await fetch(`${API_BASE}/examinations?kind=${kind}`)
  return handleResponse(res)
}

export async function fetchExaminationSummary(enrollment: string): Promise<StudentExaminationSummary> {
  const res = await fetch(`${API_BASE}/students/${enrollment}/examinations`)
  return handleResponse(res)
}

export async function createExaminationSchedule(
  enrollment: string,
  kind: ExaminationKind,
  data: { scheduled_at: string; location: string; title: string },
): Promise<ExaminationSchedule> {
  const res = await fetch(`${API_BASE}/students/${enrollment}/examinations/${kind}/schedule`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...advisorHeaders },
    body: JSON.stringify(data),
  })
  return handleResponse(res)
}

export async function confirmSchedule(scheduleId: string, kind: ExaminationKind): Promise<ExaminationSchedule> {
  const res = await fetch(`${API_BASE}/examinations/${kind}/schedules/${scheduleId}/confirm`, {
    method: 'POST',
    headers: coordinationHeaders,
  })
  return handleResponse(res)
}

export async function rejectSchedule(
  scheduleId: string,
  kind: ExaminationKind,
  reason: string,
): Promise<ExaminationSchedule> {
  const res = await fetch(`${API_BASE}/examinations/${kind}/schedules/${scheduleId}/reject`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...coordinationHeaders },
    body: JSON.stringify({ reason }),
  })
  return handleResponse(res)
}

export async function fetchExaminingBoards(enrollment: string, kind: ExaminationKind): Promise<ExaminingBoard[]> {
  const res = await fetch(`${API_BASE}/students/${enrollment}/examinations/${kind}/boards`)
  return handleResponse(res)
}

export async function createExaminingBoard(
  enrollment: string,
  kind: ExaminationKind,
  data: { chair_advisor_id: string; members: BoardMember[]; has_co_advisor: boolean },
): Promise<ExaminingBoard> {
  const res = await fetch(`${API_BASE}/students/${enrollment}/examinations/${kind}/boards`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...advisorHeaders },
    body: JSON.stringify(data),
  })
  return handleResponse(res)
}

export async function confirmBoard(boardId: string, kind: ExaminationKind): Promise<ExaminingBoard> {
  const res = await fetch(`${API_BASE}/examinations/${kind}/boards/${boardId}/confirm`, {
    method: 'POST',
    headers: coordinationHeaders,
  })
  return handleResponse(res)
}

export async function validateBoard(boardId: string, kind: ExaminationKind): Promise<BoardValidationResult> {
  const res = await fetch(`${API_BASE}/examinations/${kind}/boards/${boardId}/validate`, {
    method: 'POST',
    headers: coordinationHeaders,
  })
  return handleResponse(res)
}

export async function rejectBoard(boardId: string, kind: ExaminationKind, reason: string): Promise<ExaminingBoard> {
  const res = await fetch(`${API_BASE}/examinations/${kind}/boards/${boardId}/reject`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...coordinationHeaders },
    body: JSON.stringify({ reason }),
  })
  return handleResponse(res)
}

export async function createExaminationResult(
  enrollment: string,
  kind: ExaminationKind,
  data: { examining_board_id: string; scheduled_date: string; result: 'approved' | 'not_approved' },
): Promise<ExaminationResult> {
  const res = await fetch(`${API_BASE}/examinations/${kind}/results`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...coordinationHeaders },
    body: JSON.stringify({ student_id: enrollment, ...data }),
  })
  return handleResponse(res)
}

export async function fetchDefenseResults(enrollment: string): Promise<ExaminationResult[]> {
  const res = await fetch(`${API_BASE}/students/${enrollment}/defense-records`)
  return handleResponse(res)
}

export async function createFinalVersion(enrollment: string, proofPath: string): Promise<FinalVersion> {
  const res = await fetch(`${API_BASE}/examinations/defense/final-version`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...coordinationHeaders },
    body: JSON.stringify({ student_id: enrollment, proof_path: proofPath }),
  })
  return handleResponse(res)
}

export async function confirmConclusion(
  enrollment: string,
): Promise<{ message: string; registered_situation: string }> {
  const res = await fetch(`${API_BASE}/examinations/conclusion/confirm`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...coordinationHeaders },
    body: JSON.stringify({ student_id: enrollment }),
  })
  return handleResponse(res)
}

export async function fetchFinalVersion(enrollment: string): Promise<FinalVersion | null> {
  const res = await fetch(`${API_BASE}/students/${enrollment}/final-version`)
  if (res.status === 404) return null
  return handleResponse(res)
}

export async function fetchEligibility(enrollment: string, kind: ExaminationKind): Promise<EligibilityResult> {
  const res = await fetch(`${API_BASE}/students/${enrollment}/examinations/${kind}/checklist`)
  return handleResponse(res)
}
