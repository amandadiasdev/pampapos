import { useState } from 'react'

import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

import {
  ACADEMIC_EVENTS,
  ACADEMIC_EVENT_LABELS,
  REQUIREMENT_TYPE_LABELS,
  REQUIREMENT_TYPES,
  STUDENT_REGIME_LABELS,
  STUDENT_REGIMES,
  type AcademicEvent,
  type RequirementType,
  type StudentRegimeOption,
} from './requirementTypes'
import type { NormativeInstruction, Requirement, RequirementParameters, RequirementPayload } from './requirementsService'

type RequirementFormProps = {
  normativeInstructions: NormativeInstruction[]
  selected: Requirement | null
  isSubmitting: boolean
  onCancel: () => void
  onSubmit: (payload: RequirementPayload) => Promise<void>
}

type RequirementFormState = {
  normative_instruction_id: string
  requirement_type: RequirementType
  minimum: string
  group: string
  milestone: string
  metric: string
  minimum_level: string
  applies_to_events: AcademicEvent[]
  student_regime: StudentRegimeOption
  effective_from_semester: string
  is_retroactive: boolean
  stage_template_id: string
}

function createEmptyState(normativeInstructionId: string): RequirementFormState {
  return {
    normative_instruction_id: normativeInstructionId,
    requirement_type: 'minimum_total_credits',
    minimum: '24',
    group: '',
    milestone: 'qualification',
    metric: 'Qualis',
    minimum_level: 'A4',
    applies_to_events: ['defense'],
    student_regime: 'regular',
    effective_from_semester: '',
    is_retroactive: false,
    stage_template_id: '',
  }
}

function createInitialState(selected: Requirement | null, normativeInstructionId: string): RequirementFormState {
  if (!selected) {
    return createEmptyState(normativeInstructionId)
  }
  const applicability = selected.parameters.applicability
  return {
    normative_instruction_id: selected.normative_instruction_id,
    requirement_type: selected.requirement_type,
    minimum: String(selected.parameters.minimum || ''),
    group: selected.parameters.group || '',
    milestone: selected.parameters.milestone || 'qualification',
    metric: selected.parameters.metric || 'Qualis',
    minimum_level: selected.parameters.minimum_level || 'A4',
    applies_to_events: selected.applies_to_events,
    student_regime: applicability?.student_regime || 'regular',
    effective_from_semester: applicability?.effective_from_semester || '',
    is_retroactive: applicability?.is_retroactive || false,
    stage_template_id: selected.stage_template_id || '',
  }
}

export default function RequirementForm({
  normativeInstructions,
  selected,
  isSubmitting,
  onCancel,
  onSubmit,
}: RequirementFormProps) {
  const firstNormativeInstructionId = normativeInstructions[0]?.normative_instruction_id || ''
  const [form, setForm] = useState<RequirementFormState>(() => createInitialState(selected, firstNormativeInstructionId))

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault()
    await onSubmit({
      normative_instruction_id: form.normative_instruction_id,
      requirement_type: form.requirement_type,
      parameters: buildParameters(form),
      applies_to_events: form.applies_to_events,
      stage_template_id: form.stage_template_id || null,
    })
    setForm(createEmptyState(firstNormativeInstructionId))
  }

  function toggleEvent(academicEvent: AcademicEvent, checked: boolean) {
    const withoutEvent = form.applies_to_events.filter((event) => event !== academicEvent)
    const applies_to_events = checked ? [...withoutEvent, academicEvent] : withoutEvent
    setForm({ ...form, applies_to_events })
  }

  return (
    <Card className="border border-[#E9E7EC] bg-white">
      <CardHeader className="p-4">
        <CardTitle className="text-sm font-semibold text-[#1B1B1F]">{selected ? 'Editar exigência' : 'Cadastrar exigência'}</CardTitle>
      </CardHeader>
      <CardContent className="p-4 pt-0">
        <form className="space-y-4" onSubmit={handleSubmit}>
          <div className="grid gap-4 md:grid-cols-2">
            <SelectField
              label="Instrução normativa"
              value={form.normative_instruction_id}
              onChange={(normative_instruction_id) => setForm({ ...form, normative_instruction_id })}
              options={normativeInstructions.map((normativeInstruction) => ({
                value: normativeInstruction.normative_instruction_id,
                label: `${normativeInstruction.code} - ${normativeInstruction.title}`,
              }))}
            />
            <SelectField
              label="Tipo de exigência"
              value={form.requirement_type}
              onChange={(requirement_type) => setForm({ ...form, requirement_type: requirement_type as RequirementType })}
              options={REQUIREMENT_TYPES.map((requirementType) => ({
                value: requirementType,
                label: REQUIREMENT_TYPE_LABELS[requirementType],
              }))}
            />
          </div>

          <RequirementParametersFields form={form} onChange={setForm} />

          <div className="grid gap-4 md:grid-cols-2">
            <SelectField
              label="Regime"
              value={form.student_regime}
              onChange={(student_regime) => setForm({ ...form, student_regime: student_regime as StudentRegimeOption })}
              options={STUDENT_REGIMES.map((studentRegime) => ({
                value: studentRegime,
                label: STUDENT_REGIME_LABELS[studentRegime],
              }))}
            />
            <TextField
              label="Semestre inicial"
              value={form.effective_from_semester}
              onChange={(effective_from_semester) => setForm({ ...form, effective_from_semester })}
              placeholder="Ex: 2026-1"
            />
            <TextField
              label="Modelo de marco"
              value={form.stage_template_id}
              onChange={(stage_template_id) => setForm({ ...form, stage_template_id })}
              placeholder="Opcional"
            />
            <label className="flex items-center gap-2 pt-8 text-body-medium">
              <Checkbox
                checked={form.is_retroactive}
                onCheckedChange={(value) => setForm({ ...form, is_retroactive: value === true })}
              />
              Aplicar retroativamente
            </label>
          </div>

          <fieldset className="space-y-2">
            <legend className="text-sm font-semibold text-[#1B1B1F]">Eventos acadêmicos</legend>
            <div className="flex flex-wrap gap-4">
              {ACADEMIC_EVENTS.map((academicEvent) => (
                <label key={academicEvent} className="flex items-center gap-2 text-body-medium">
                  <Checkbox
                    checked={form.applies_to_events.includes(academicEvent)}
                    onCheckedChange={(value) => toggleEvent(academicEvent, value === true)}
                  />
                  {ACADEMIC_EVENT_LABELS[academicEvent]}
                </label>
              ))}
            </div>
          </fieldset>

          <div className="flex gap-2">
            <Button
              type="submit"
              disabled={isSubmitting || !form.normative_instruction_id || form.applies_to_events.length === 0}
            >
              {selected ? 'Salvar exigência' : 'Cadastrar exigência'}
            </Button>
            {selected && (
              <Button type="button" variant="ghost" onClick={onCancel}>
                Cancelar
              </Button>
            )}
          </div>
        </form>
      </CardContent>
    </Card>
  )
}

function buildParameters(form: RequirementFormState): RequirementParameters {
  const applicability = {
    student_regime: form.student_regime,
    effective_from_semester: form.effective_from_semester,
    is_retroactive: form.is_retroactive,
  }

  if (form.requirement_type === 'minimum_group_credits') {
    return { group: form.group, minimum: Number(form.minimum || 0), applicability }
  }
  if (form.requirement_type === 'milestone_approved') {
    return { milestone: form.milestone, applicability }
  }
  if (form.requirement_type === 'production_with_min_relevance') {
    return { metric: form.metric, minimum_level: form.minimum_level, applicability }
  }
  if (form.requirement_type === 'patent_or_production') {
    return { minimum_level: form.minimum_level, applicability }
  }
  if (form.requirement_type === 'minimum_total_credits' || form.requirement_type === 'minimum_course_credits') {
    return { minimum: Number(form.minimum || 0), applicability }
  }
  return { applicability }
}

function RequirementParametersFields({
  form,
  onChange,
}: {
  form: RequirementFormState
  onChange: (form: RequirementFormState) => void
}) {
  if (form.requirement_type === 'minimum_group_credits') {
    return (
      <div className="grid gap-4 md:grid-cols-2">
        <TextField label="Grupo" value={form.group} onChange={(group) => onChange({ ...form, group })} />
        <TextField label="Créditos mínimos" value={form.minimum} onChange={(minimum) => onChange({ ...form, minimum })} />
      </div>
    )
  }
  if (form.requirement_type === 'milestone_approved') {
    return <TextField label="Marco" value={form.milestone} onChange={(milestone) => onChange({ ...form, milestone })} />
  }
  if (form.requirement_type === 'production_with_min_relevance') {
    return (
      <div className="grid gap-4 md:grid-cols-2">
        <TextField label="Métrica" value={form.metric} onChange={(metric) => onChange({ ...form, metric })} />
        <TextField
          label="Nível mínimo"
          value={form.minimum_level}
          onChange={(minimum_level) => onChange({ ...form, minimum_level })}
        />
      </div>
    )
  }
  if (form.requirement_type === 'patent_or_production') {
    return (
      <TextField
        label="Nível mínimo da produção"
        value={form.minimum_level}
        onChange={(minimum_level) => onChange({ ...form, minimum_level })}
      />
    )
  }
  if (form.requirement_type === 'minimum_total_credits' || form.requirement_type === 'minimum_course_credits') {
    return <TextField label="Créditos mínimos" value={form.minimum} onChange={(minimum) => onChange({ ...form, minimum })} />
  }
  return null
}

function SelectField({
  label,
  value,
  options,
  onChange,
}: {
  label: string
  value: string
  options: { value: string; label: string }[]
  onChange: (value: string) => void
}) {
  return (
    <div className="space-y-2">
      <Label>{label}</Label>
      <Select value={value} onValueChange={onChange}>
        <SelectTrigger>
          <SelectValue placeholder={label} />
        </SelectTrigger>
        <SelectContent>
          {options.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  )
}

function TextField({
  label,
  value,
  onChange,
  placeholder,
}: {
  label: string
  value: string
  onChange: (value: string) => void
  placeholder?: string
}) {
  const id = label.toLowerCase().replaceAll(' ', '-')
  return (
    <div className="space-y-2">
      <Label htmlFor={id}>{label}</Label>
      <Input id={id} value={value} placeholder={placeholder} onChange={(event) => onChange(event.target.value)} />
    </div>
  )
}
