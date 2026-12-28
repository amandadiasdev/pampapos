import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

import type { NormativeInstruction } from './requirementsService'

type NormativeInstructionListProps = {
  normativeInstructions: NormativeInstruction[]
  onDeactivate: (normativeInstructionId: string) => Promise<void>
  onEdit: (normativeInstruction: NormativeInstruction) => void
}

export default function NormativeInstructionList({
  normativeInstructions,
  onDeactivate,
  onEdit,
}: NormativeInstructionListProps) {
  if (normativeInstructions.length === 0) {
    return <Card className="border border-[#E9E7EC] bg-white p-4 text-muted-foreground">Nenhuma normativa cadastrada.</Card>
  }

  return (
    <section className="grid gap-3 lg:grid-cols-2 2xl:grid-cols-3">
      {normativeInstructions.map((normativeInstruction) => (
        <Card key={normativeInstruction.normative_instruction_id} className="border border-[#E9E7EC] bg-white">
          <CardHeader className="p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <CardTitle className="text-sm font-semibold text-[#1B1B1F]">{normativeInstruction.code}</CardTitle>
              <Badge variant={normativeInstruction.active ? 'success' : 'neutral'}>
                {normativeInstruction.active ? 'Ativa' : 'Inativa'}
              </Badge>
            </div>
            <CardDescription className="text-xs text-[#44474F]">{normativeInstruction.title}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 p-4 pt-0">
            <p className="text-sm text-[#44474F]">{normativeInstruction.summary}</p>
            {normativeInstruction.effective_from && (
              <p className="text-label-large text-muted-foreground">Vigência: {normativeInstruction.effective_from}</p>
            )}
            <div className="flex gap-2">
              <Button type="button" variant="outline" onClick={() => onEdit(normativeInstruction)}>
                Editar
              </Button>
              <Button
                type="button"
                variant="destructive"
                disabled={!normativeInstruction.active}
                onClick={() => void onDeactivate(normativeInstruction.normative_instruction_id)}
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
