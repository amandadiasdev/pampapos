export const REQUIREMENT_TYPES = [
  'minimum_total_credits',
  'minimum_course_credits',
  'minimum_group_credits',
  'milestone_approved',
  'production_with_min_relevance',
  'patent_or_production',
  'defense_approved',
  'final_version_delivered',
] as const

export type RequirementType = (typeof REQUIREMENT_TYPES)[number]

export const REQUIREMENT_TYPE_LABELS: Record<RequirementType, string> = {
  minimum_total_credits: 'Créditos totais mínimos',
  minimum_course_credits: 'Créditos mínimos em disciplinas',
  minimum_group_credits: 'Créditos mínimos por grupo',
  milestone_approved: 'Marco aprovado',
  production_with_min_relevance: 'Produção com relevância mínima',
  patent_or_production: 'Patente ou produção',
  defense_approved: 'Defesa aprovada',
  final_version_delivered: 'Versão final entregue',
}

export const ACADEMIC_EVENTS = ['qualification', 'defense', 'conclusion'] as const

export type AcademicEvent = (typeof ACADEMIC_EVENTS)[number]

export const ACADEMIC_EVENT_LABELS: Record<AcademicEvent, string> = {
  qualification: 'Qualificação',
  defense: 'Defesa',
  conclusion: 'Conclusão',
}

export const STUDENT_REGIMES = ['regular', 'special', 'all'] as const

export type StudentRegimeOption = (typeof STUDENT_REGIMES)[number]

export const STUDENT_REGIME_LABELS: Record<StudentRegimeOption, string> = {
  regular: 'Regular',
  special: 'Especial',
  all: 'Todos',
}
