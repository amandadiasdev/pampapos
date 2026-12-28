const API_BASE = 'http://localhost:8000'

export interface WorkPlan {
  work_plan_id: string
  enrollment: string
  title: string
  study_plan: StudyPlan
  work_plan_template_id?: string | null
}

export interface PlannedActivity {
  activity_id?: string
  name: string
  credits: number
  expected_semester: string
}

export interface StudyPlan {
  course_name: string
  research_line: string
  entry_semester: string
  expected_completion_semester: string
  planned_activities: PlannedActivity[]
  other_activities: OtherActivity[]
  target_venues: string[]
  research_theme: string
}

export interface OtherActivity {
  title: string
  is_done: boolean
}

export interface Stage {
  stage_id: string
  work_plan_id: string
  title: string
}

export type TaskStatus = 'pending' | 'reported_done' | 'closed'

export interface Task {
  task_id: string
  stage_id: string
  title: string
  status: TaskStatus
}

export interface StageCompletion {
  stage_id: string
  status: 'pending' | 'awaiting_review' | 'fulfilled'
}

async function readError(response: Response, fallback: string): Promise<string> {
  try {
    const error = await response.json()
    return error.detail || fallback
  } catch {
    return fallback
  }
}

export class SpecialRegimeWorkPlanError extends Error {}

export async function createWorkPlan(
  enrollment: string,
  title: string,
  studyPlan: StudyPlan,
  workPlanTemplateId: string | null = null,
): Promise<WorkPlan> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/work-plan`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, study_plan: studyPlan, work_plan_template_id: workPlanTemplateId }),
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao criar plano de estudos.')
    throw new Error(message)
  }

  return response.json()
}

export async function fetchWorkPlan(enrollment: string): Promise<WorkPlan | null> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/work-plan`)

  if (response.status === 404) {
    return null
  }

  if (response.status === 403) {
    const message = await readError(response, 'Discente de regime especial não possui plano de estudos.')
    throw new SpecialRegimeWorkPlanError(message)
  }

  if (!response.ok) {
    const message = await readError(response, 'Erro ao carregar plano de estudos.')
    throw new Error(message)
  }

  return response.json()
}

export async function updateWorkPlan(enrollment: string, title: string, studyPlan: StudyPlan): Promise<WorkPlan> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/work-plan`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, study_plan: studyPlan }),
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao salvar plano de estudos.')
    throw new Error(message)
  }

  return response.json()
}

export async function createStage(workPlanId: string, title: string): Promise<Stage> {
  const response = await fetch(`${API_BASE}/work-plans/${workPlanId}/stages`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title }),
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao criar etapa.')
    throw new Error(message)
  }

  return response.json()
}

export async function fetchStudentStages(enrollment: string): Promise<Stage[]> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/stages`)

  if (!response.ok) {
    const message = await readError(response, 'Erro ao carregar atividades previstas.')
    throw new Error(message)
  }

  return response.json()
}

export async function updateStage(stageId: string, title: string): Promise<Stage> {
  const response = await fetch(`${API_BASE}/stages/${stageId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title }),
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao editar atividade prevista.')
    throw new Error(message)
  }

  return response.json()
}

export async function deleteStage(stageId: string): Promise<void> {
  const response = await fetch(`${API_BASE}/stages/${stageId}`, {
    method: 'DELETE',
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao excluir atividade prevista.')
    throw new Error(message)
  }
}

export async function createTask(stageId: string, title: string): Promise<Task> {
  const response = await fetch(`${API_BASE}/stages/${stageId}/tasks`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title }),
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao criar tarefa.')
    throw new Error(message)
  }

  return response.json()
}

export async function updateTask(taskId: string, title: string): Promise<Task> {
  const response = await fetch(`${API_BASE}/tasks/${taskId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title }),
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao editar tarefa.')
    throw new Error(message)
  }

  return response.json()
}

export async function reportTaskDone(taskId: string, actorId: string): Promise<Task> {
  const response = await fetch(`${API_BASE}/tasks/${taskId}/report-done`, {
    method: 'POST',
    headers: { 'X-Actor-Role': 'student', 'X-Actor-Id': actorId },
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao informar tarefa como concluída.')
    throw new Error(message)
  }

  return response.json()
}

export async function closeTask(taskId: string, actorId: string): Promise<Task> {
  const response = await fetch(`${API_BASE}/tasks/${taskId}/close`, {
    method: 'POST',
    headers: { 'X-Actor-Role': 'advisor', 'X-Actor-Id': actorId },
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao fechar tarefa.')
    throw new Error(message)
  }

  return response.json()
}

export async function reopenTask(taskId: string, actorId: string): Promise<Task> {
  const response = await fetch(`${API_BASE}/tasks/${taskId}/reopen`, {
    method: 'POST',
    headers: { 'X-Actor-Role': 'advisor', 'X-Actor-Id': actorId },
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao reabrir tarefa.')
    throw new Error(message)
  }

  return response.json()
}

export async function fetchStageCompletion(stageId: string): Promise<StageCompletion> {
  const response = await fetch(`${API_BASE}/stages/${stageId}/completion`)

  if (!response.ok) {
    const message = await readError(response, 'Erro ao carregar conclusão da etapa.')
    throw new Error(message)
  }

  return response.json()
}

export async function addPlannedActivity(
  enrollment: string,
  activity: { name: string; credits: number; expected_semester: string },
  actorId: string,
): Promise<PlannedActivity> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/work-plan/planned-activities`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Actor-Role': 'advisor', 'X-Actor-Id': actorId },
    body: JSON.stringify(activity),
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao adicionar componente previsto.')
    throw new Error(message)
  }

  return response.json()
}

export async function removePlannedActivity(enrollment: string, activityId: string, actorId: string): Promise<void> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/work-plan/planned-activities/${activityId}`, {
    method: 'DELETE',
    headers: { 'X-Actor-Role': 'advisor', 'X-Actor-Id': actorId },
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao remover componente previsto.')
    throw new Error(message)
  }
}

export async function deleteTask(taskId: string): Promise<void> {
  const response = await fetch(`${API_BASE}/tasks/${taskId}`, {
    method: 'DELETE',
  })

  if (!response.ok) {
    const message = await readError(response, 'Erro ao excluir tarefa.')
    throw new Error(message)
  }
}

export async function fetchStudentTasks(enrollment: string): Promise<Task[]> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/tasks`)

  if (!response.ok) {
    const message = await readError(response, 'Erro ao carregar tarefas.')
    throw new Error(message)
  }

  return response.json()
}
