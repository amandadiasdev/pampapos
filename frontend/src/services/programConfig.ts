const API_BASE = 'http://localhost:8000'

export interface NormativeInstruction {
  code: string
  title: string
  summary: string
  active: boolean
}

export interface CourseConfig {
  name: string
  credits: number
}

export interface ProgramConfig {
  active_types: string[]
  enrollment_digits: number
  scores_by_type: Record<string, number>
  score_bonus_by_qualis: Record<string, number>
  production_credit_limits: Record<string, number>
  min_total: number
  min_from_courses: number
  min_per_group: Record<string, number>
  teaching_internship_credits: Record<string, number>
  remaining_credits: number
  course_catalog_by_group: Record<string, CourseConfig[]>
  qualis_levels: string[]
  qualifying_qualis: string[]
  research_lines: string[]
  defense_requirements: Record<string, boolean | number>
  progress_seminar: Record<string, boolean | number | string>
  situations_by_regime: Record<string, string[]>
  student_regimes: Record<string, Record<string, boolean | string>>
  faculty_accreditation: {
    doctoral_degree_required: boolean
    evaluation_years: number
    best_outputs_count: number
    collaborator_min_score: number
    permanent_min_score: number
    qualifying_qualis: string[]
    score_by_qualis: Record<string, number>
    patent_score: number
  }
  scholarship_committee: Record<string, boolean | number>
  normative_instructions: NormativeInstruction[]
}

export async function getProgramConfig(): Promise<ProgramConfig> {
  const response = await fetch(`${API_BASE}/program-config`)
  if (!response.ok) {
    throw new Error('Erro ao carregar configurações do programa.')
  }
  return response.json()
}

export async function updateProgramConfig(config: ProgramConfig): Promise<ProgramConfig> {
  const response = await fetch(`${API_BASE}/program-config`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(config),
  })
  if (!response.ok) {
    throw new Error('Erro ao salvar configurações do programa.')
  }
  return response.json()
}
