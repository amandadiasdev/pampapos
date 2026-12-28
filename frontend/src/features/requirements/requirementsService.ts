import type { AcademicEvent, RequirementType, StudentRegimeOption } from './requirementTypes'

const API_BASE = 'http://localhost:8000'

export interface NormativeInstruction {
  normative_instruction_id: string
  code: string
  title: string
  summary: string
  effective_from: string | null
  active: boolean
}

export interface RequirementApplicability {
  student_regime: StudentRegimeOption
  effective_from_semester: string
  is_retroactive: boolean
}

export interface RequirementParameters {
  minimum?: number
  group?: string
  milestone?: string
  metric?: string
  minimum_level?: string
  applicability: RequirementApplicability
}

export interface Requirement {
  requirement_id: string
  normative_instruction_id: string
  requirement_type: RequirementType
  parameters: RequirementParameters
  applies_to_events: AcademicEvent[]
  stage_template_id: string | null
  active: boolean
}

export interface NormativeInstructionPayload {
  code: string
  title: string
  summary: string
  effective_from: string | null
}

export interface RequirementPayload {
  normative_instruction_id: string
  requirement_type: RequirementType
  parameters: RequirementParameters
  applies_to_events: AcademicEvent[]
  stage_template_id: string | null
}

async function readError(response: Response, fallback: string): Promise<string> {
  try {
    const error = await response.json()
    return error.detail || fallback
  } catch {
    return fallback
  }
}

export async function fetchNormativeInstructions(): Promise<NormativeInstruction[]> {
  const response = await fetch(`${API_BASE}/requirements/normative-instructions`)
  if (!response.ok) {
    const message = await readError(response, 'Erro ao carregar normativas.')
    throw new Error(message)
  }
  return response.json()
}

export async function createNormativeInstruction(payload: NormativeInstructionPayload): Promise<NormativeInstruction> {
  const response = await fetch(`${API_BASE}/requirements/normative-instructions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) {
    const message = await readError(response, 'Erro ao criar normativa.')
    throw new Error(message)
  }
  return response.json()
}

export async function updateNormativeInstruction(
  normativeInstructionId: string,
  payload: NormativeInstructionPayload,
): Promise<NormativeInstruction> {
  const response = await fetch(`${API_BASE}/requirements/normative-instructions/${normativeInstructionId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) {
    const message = await readError(response, 'Erro ao editar normativa.')
    throw new Error(message)
  }
  return response.json()
}

export async function deactivateNormativeInstruction(normativeInstructionId: string): Promise<NormativeInstruction> {
  const response = await fetch(`${API_BASE}/requirements/normative-instructions/${normativeInstructionId}/deactivate`, {
    method: 'POST',
  })
  if (!response.ok) {
    const message = await readError(response, 'Erro ao desativar normativa.')
    throw new Error(message)
  }
  return response.json()
}

export async function fetchRequirements(): Promise<Requirement[]> {
  const response = await fetch(`${API_BASE}/requirements`)
  if (!response.ok) {
    const message = await readError(response, 'Erro ao carregar exigências.')
    throw new Error(message)
  }
  return response.json()
}

export async function createRequirement(payload: RequirementPayload): Promise<Requirement> {
  const response = await fetch(`${API_BASE}/requirements`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) {
    const message = await readError(response, 'Erro ao criar exigência.')
    throw new Error(message)
  }
  return response.json()
}

export async function updateRequirement(requirementId: string, payload: RequirementPayload): Promise<Requirement> {
  const response = await fetch(`${API_BASE}/requirements/${requirementId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) {
    const message = await readError(response, 'Erro ao editar exigência.')
    throw new Error(message)
  }
  return response.json()
}

export async function deactivateRequirement(requirementId: string): Promise<Requirement> {
  const response = await fetch(`${API_BASE}/requirements/${requirementId}/deactivate`, {
    method: 'POST',
  })
  if (!response.ok) {
    const message = await readError(response, 'Erro ao desativar exigência.')
    throw new Error(message)
  }
  return response.json()
}
