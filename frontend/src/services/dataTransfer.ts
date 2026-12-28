const API_BASE = 'http://localhost:8000'

export const DATA_TOPICS = [
  ['registrations', 'Cadastros'],
  ['work_plans', 'Planos de estudos'],
  ['credits_and_milestones', 'Créditos e marcos'],
  ['activities_and_productions', 'Atividades e produções'],
  ['examinations', 'Exames'],
  ['requests_and_deadlines', 'Solicitações e prazos'],
  ['rules_and_templates', 'Regras e modelos'],
] as const

export type DataTopic = (typeof DATA_TOPICS)[number][0]
export type ExportFormat = 'json' | 'csv'

export interface ImportCounts {
  created: number
  updated: number
  unchanged: number
  invalid: number
  warnings: number
}

export interface ImportPreview {
  topics: Partial<Record<DataTopic, ImportCounts>>
  total_changes: number
  can_import: boolean
}

function actorHeaders(actorId: string): Record<string, string> {
  return {
    'X-Actor-Id': actorId,
    'X-Actor-Role': 'coordination',
  }
}

async function responseError(response: Response, fallback: string): Promise<Error> {
  try {
    const body = await response.json() as { detail?: string }
    return new Error(body.detail || fallback)
  } catch {
    return new Error(fallback)
  }
}

export async function exportData(
  format: ExportFormat,
  topics: DataTopic[],
  enrollments: string[] | null,
  actorId: string,
): Promise<void> {
  const response = await fetch(`${API_BASE}/data-transfer/export`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...actorHeaders(actorId) },
    body: JSON.stringify({ format, topics, enrollments }),
  })
  if (!response.ok) throw await responseError(response, 'Erro ao exportar dados.')

  const url = URL.createObjectURL(await response.blob())
  const link = document.createElement('a')
  link.href = url
  link.download = format === 'json' ? 'pampapos-data.json' : 'pampapos-data.zip'
  link.click()
  URL.revokeObjectURL(url)
}

function importForm(file: File, topics: DataTopic[]): FormData {
  const form = new FormData()
  form.append('file', file)
  form.append('topics', JSON.stringify(topics))
  return form
}

export async function previewDataImport(
  file: File,
  topics: DataTopic[],
  actorId: string,
): Promise<ImportPreview> {
  const response = await fetch(`${API_BASE}/data-transfer/import/preview`, {
    method: 'POST',
    headers: actorHeaders(actorId),
    body: importForm(file, topics),
  })
  if (!response.ok) throw await responseError(response, 'Erro ao analisar dados para importação.')
  return response.json()
}

export async function confirmDataImport(
  file: File,
  topics: DataTopic[],
  actorId: string,
): Promise<number> {
  const response = await fetch(`${API_BASE}/data-transfer/import`, {
    method: 'POST',
    headers: actorHeaders(actorId),
    body: importForm(file, topics),
  })
  if (!response.ok) throw await responseError(response, 'Erro ao importar dados.')
  const result = await response.json() as { imported: number }
  return result.imported
}
