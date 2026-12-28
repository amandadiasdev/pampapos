import { useCallback, useEffect, useMemo, useState } from 'react'
import { CheckCircle2, Loader2, XCircle } from 'lucide-react'

import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { createMilestone, fetchMilestones, type Milestone, type MilestoneData } from '@/services/milestones'

type MilestoneKind = MilestoneData['kind']
type MilestoneStatus = MilestoneData['status']

const MILESTONE_OPTIONS: { kind: MilestoneKind; label: string; description: string }[] = [
  {
    kind: 'qualification',
    label: 'Qualificação',
    description: 'Registro de aprovação no exame de qualificação.',
  },
  {
    kind: 'progress_seminar',
    label: 'Seminário de andamento',
    description: 'Apresentação obrigatória de andamento da pesquisa.',
  },
  {
    kind: 'teaching_internship',
    label: 'Estágio de docência',
    description: 'Atividade docente obrigatória ou dispensada.',
  },
  {
    kind: 'proficiency',
    label: 'Proficiência',
    description: 'Comprovação de proficiência em língua estrangeira.',
  },
]

const STATUS_LABELS: Record<MilestoneStatus, string> = {
  approved: 'Cumprido',
  pending: 'Pendente',
  waived: 'Dispensado',
}

const STATUS_BADGES: Record<MilestoneStatus, 'success' | 'neutral' | 'warning'> = {
  approved: 'success',
  pending: 'neutral',
  waived: 'warning',
}

export default function MilestonesPage({ enrollment }: { enrollment: string }) {
  const [milestones, setMilestones] = useState<Milestone[]>([])
  const [updatingKind, setUpdatingKind] = useState<MilestoneKind | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  const milestoneByKind = useMemo(() => {
    const entries = milestones.map((milestone) => [milestone.kind, milestone] as const)
    const milestoneMap = Object.fromEntries(entries) as Partial<Record<MilestoneKind, Milestone>>
    return milestoneMap
  }, [milestones])

  const loadMilestones = useCallback(async () => {
    const data = await fetchMilestones(enrollment)
    setMilestones(data)
  }, [enrollment])

  useEffect(() => {
    let shouldUpdate = true

    async function load() {
      try {
        const data = await fetchMilestones(enrollment)
        if (shouldUpdate) {
          setMilestones(data)
          setError(null)
        }
      } catch (caught: unknown) {
        if (shouldUpdate) {
          setError(caught instanceof Error ? caught.message : 'Erro ao carregar marcos.')
        }
      } finally {
        if (shouldUpdate) {
          setIsLoading(false)
        }
      }
    }

    void load()
    return () => {
      shouldUpdate = false
    }
  }, [enrollment])

  async function updateMilestone(kind: MilestoneKind, status: MilestoneStatus) {
    setUpdatingKind(kind)
    setError(null)
    setSuccess(null)

    try {
      await createMilestone(enrollment, { kind, status })
      await loadMilestones()
      setSuccess(`${milestoneLabel(kind)} atualizado para ${STATUS_LABELS[status].toLowerCase()}.`)
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Erro ao atualizar marco.')
    } finally {
      setUpdatingKind(null)
    }
  }

  return (
    <main className="w-full space-y-4">
      <header>
        <h1 className="text-base font-semibold text-[#1B1B1F]">Marcos acadêmicos</h1>
        <p className="text-xs text-[#44474F]">Edite os marcos usados nos checklists e na aptidão de defesa.</p>
      </header>

      {error && (
        <Alert variant="destructive">
          <XCircle className="size-4" />
          <AlertTitle>Atenção</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {success && (
        <Alert className="bg-success-bg text-success-foreground">
          <CheckCircle2 className="size-4" />
          <AlertTitle>Sucesso</AlertTitle>
          <AlertDescription>{success}</AlertDescription>
        </Alert>
      )}

      {isLoading ? (
        <div className="flex h-48 items-center justify-center rounded-lg border border-[#E9E7EC] bg-white">
          <Loader2 className="size-8 animate-spin text-primary" />
        </div>
      ) : (
        <Card>
          <CardHeader className="p-4">
            <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Checklist de marcos</CardTitle>
            <CardDescription className="text-xs text-[#44474F]">
              O orientador pode atualizar estes estados sempre que o plano acadêmico mudar.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 p-4 pt-0">
            {MILESTONE_OPTIONS.map((option) => {
              const milestone = milestoneByKind[option.kind]
              const status = milestone?.status ?? 'pending'
              const isApproved = status === 'approved'
              const isUpdating = updatingKind === option.kind

              return (
                <div key={option.kind} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-[#E9E7EC] bg-white p-3 hover:bg-[#FAF8FD]">
                  <div className="flex min-w-0 items-start gap-3">
                    <Checkbox
                      checked={isApproved}
                      disabled={isUpdating}
                      onCheckedChange={(checked) => {
                        const nextStatus = checked === true ? 'approved' : 'pending'
                        void updateMilestone(option.kind, nextStatus)
                      }}
                    />
                    <div className="min-w-0">
                      <Label className="text-sm font-medium text-[#1B1B1F]">{option.label}</Label>
                      <p className="text-xs text-[#44474F]">{option.description}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant={STATUS_BADGES[status]}>{STATUS_LABELS[status]}</Badge>
                    <Select
                      value={status}
                      disabled={isUpdating}
                      onValueChange={(value) => void updateMilestone(option.kind, value as MilestoneStatus)}
                    >
                      <SelectTrigger className="w-36">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="pending">Pendente</SelectItem>
                        <SelectItem value="approved">Cumprido</SelectItem>
                        <SelectItem value="waived">Dispensado</SelectItem>
                      </SelectContent>
                    </Select>
                    {isUpdating && <Loader2 className="size-4 animate-spin text-primary" />}
                  </div>
                </div>
              )
            })}
          </CardContent>
        </Card>
      )}
    </main>
  )
}

function milestoneLabel(kind: MilestoneKind): string {
  const option = MILESTONE_OPTIONS.find((candidate) => candidate.kind === kind)
  const label = option?.label ?? kind
  return label
}
