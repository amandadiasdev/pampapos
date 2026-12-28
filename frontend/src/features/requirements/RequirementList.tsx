import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

import { ACADEMIC_EVENT_LABELS, REQUIREMENT_TYPE_LABELS } from './requirementTypes'
import type { NormativeInstruction, Requirement } from './requirementsService'

type RequirementListProps = {
  requirements: Requirement[]
  normativeInstructions: NormativeInstruction[]
  onDeactivate: (requirementId: string) => Promise<void>
  onEdit: (requirement: Requirement) => void
}

export default function RequirementList({
  requirements,
  normativeInstructions,
  onDeactivate,
  onEdit,
}: RequirementListProps) {
  if (requirements.length === 0) {
    return <Card className="border border-[#E9E7EC] bg-white p-4 text-muted-foreground">Nenhuma exigência cadastrada.</Card>
  }

  return (
    <section className="grid gap-3 lg:grid-cols-2 2xl:grid-cols-3">
      {requirements.map((requirement) => (
        <Card key={requirement.requirement_id} className="border border-[#E9E7EC] bg-white">
          <CardHeader className="p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <CardTitle className="text-sm font-semibold text-[#1B1B1F]">{REQUIREMENT_TYPE_LABELS[requirement.requirement_type]}</CardTitle>
              <Badge variant={requirement.active ? 'success' : 'neutral'}>
                {requirement.active ? 'Ativa' : 'Inativa'}
              </Badge>
            </div>
            <CardDescription className="text-xs text-[#44474F]">{getNormativeLabel(requirement.normative_instruction_id, normativeInstructions)}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 p-4 pt-0">
            <p className="text-sm text-[#44474F]">
              Eventos: {requirement.applies_to_events.map((event) => ACADEMIC_EVENT_LABELS[event]).join(', ')}
            </p>
            <p className="text-sm text-[#44474F]">
              Regime: {requirement.parameters.applicability?.student_regime || 'regular'}
            </p>
            {requirement.stage_template_id && (
              <p className="text-label-large text-muted-foreground">Modelo de marco: {requirement.stage_template_id}</p>
            )}
            <div className="flex gap-2">
              <Button type="button" variant="outline" onClick={() => onEdit(requirement)}>
                Editar
              </Button>
              <Button
                type="button"
                variant="destructive"
                disabled={!requirement.active}
                onClick={() => void onDeactivate(requirement.requirement_id)}
              >
                Desativar
              </Button>
            </div>
          </CardContent>
        </Card>
      ))}
    </section>
  )
}

function getNormativeLabel(normativeInstructionId: string, normativeInstructions: NormativeInstruction[]): string {
  const normativeInstruction = normativeInstructions.find((item) => item.normative_instruction_id === normativeInstructionId)
  if (!normativeInstruction) {
    return 'Normativa não encontrada'
  }
  return `${normativeInstruction.code} - ${normativeInstruction.title}`
}
