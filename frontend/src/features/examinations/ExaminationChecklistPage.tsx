import { useEffect, useState } from 'react'
import { CheckCircle2, CircleDashed, Clock, ShieldCheck } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { fetchEligibility } from './examinationService'
import type { EligibilityConditionItem, EligibilityResult, ExaminationKind } from './examinationTypes'

interface Props {
  enrollment: string
  kind: ExaminationKind
}

const kindLabel: Record<ExaminationKind, string> = {
  qualification: 'Qualificação',
  defense: 'Defesa',
}

type ConditionDisplay = {
  key: string
  fulfilled: boolean
  label: string
  description: string
}

const conditionContent: Record<string, { label: string; description: string }> = {
  total_credits_ok: {
    label: 'Créditos totais',
    description: 'A carga horária mínima exigida pelo programa foi integralizada.',
  },
  course_credits_ok: {
    label: 'Créditos em disciplinas',
    description: 'O mínimo de créditos provenientes de disciplinas foi cumprido.',
  },
  seminar_presented: {
    label: 'Seminário de andamento',
    description: 'A apresentação obrigatória do andamento da pesquisa foi realizada.',
  },
  internship_done: {
    label: 'Estágio de docência',
    description: 'O estágio foi aprovado ou a dispensa correspondente foi reconhecida.',
  },
  proficiency_approved: {
    label: 'Proficiência em língua estrangeira',
    description: 'A proficiência exigida pelo programa foi aprovada.',
  },
  qualification_approved: {
    label: 'Qualificação aprovada',
    description: 'O resultado de aprovação no exame de qualificação está registrado.',
  },
  qualis_a4_or_patent: {
    label: 'Produção acadêmica ou patente',
    description: 'Há produção aceita no nível exigido ou patente registrada.',
  },
}

export default function ExaminationChecklistPage({ enrollment, kind }: Props) {
  const [eligibility, setEligibility] = useState<EligibilityResult | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    async function loadEligibility() {
      try {
        const result = await fetchEligibility(enrollment, kind)
        if (active) setEligibility(result)
      } catch (loadError) {
        if (active) setError(loadError instanceof Error ? loadError.message : String(loadError))
      } finally {
        if (active) setLoading(false)
      }
    }
    void loadEligibility()
    return () => {
      active = false
    }
  }, [enrollment, kind])

  if (loading) return <p className="text-body-medium text-muted-foreground">Carregando checklist...</p>
  if (error) return <p className="text-body-medium text-destructive">{error}</p>

  const conditionItems = eligibility?.condition_items
  const legacyEntries = Object.entries(eligibility?.conditions ?? {}).filter(
    (entry): entry is [string, boolean] => typeof entry[1] === 'boolean',
  )

  const conditions: ConditionDisplay[] = conditionItems
    ? conditionItems.map((item: EligibilityConditionItem) => {
        const content = conditionContent[item.requirement_type] ?? {
          label: item.requirement_id,
          description: 'Condição acadêmica avaliada pelo sistema.',
        }
        const label =
          item.normative_instruction_code && item.normative_instruction_code !== '' ? `${content.label} (${item.normative_instruction_code})` : content.label
        return {
          key: item.requirement_id,
          fulfilled: item.fulfilled,
          label,
          description: content.description,
        }
      })
    : legacyEntries.map(([key, value]) => {
        const content = conditionContent[key] ?? {
          label: key.replaceAll('_', ' '),
          description: 'Condição acadêmica avaliada pelo sistema.',
        }
        return {
          key,
          fulfilled: value,
          label: content.label,
          description: content.description,
        }
      })

  const fulfilledCount = conditions.filter((condition) => condition.fulfilled).length
  const progress = conditions.length > 0 ? Math.round((fulfilledCount / conditions.length) * 100) : 0
  const reason =
    typeof eligibility?.conditions === 'object' && !Array.isArray(eligibility.conditions)
      ? (eligibility.conditions as Record<string, unknown>)["reason"]
      : undefined

  return (
    <Card className="overflow-hidden border border-[#E9E7EC] bg-white">
      <CardHeader className="border-b border-[#E9E7EC] bg-[#FAF8FD] p-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-1">
            <CardTitle className="flex items-center gap-2 text-sm font-semibold text-[#1B1B1F]">
              <ShieldCheck className="size-5 text-primary" />
              Aptidão à {kindLabel[kind]}
            </CardTitle>
            <p className="text-xs text-[#44474F]">
              Acompanhamento das condições acadêmicas para confirmação oficial do exame.
            </p>
          </div>
          {eligibility?.eligible ? (
            <Badge className="bg-success-bg text-success-foreground">
              <CheckCircle2 className="mr-1 size-4" />
              Apta
            </Badge>
          ) : (
            <Badge variant="outline" className="border-warning bg-warning-bg text-warning-foreground">
              <Clock className="mr-1 size-4" />
              Com pendências
            </Badge>
          )}
        </div>
      </CardHeader>
      <CardContent className="space-y-4 p-4">
        {conditions.length > 0 && (
          <div className="rounded-md border border-[#E9E7EC] bg-white p-4">
            <div className="mb-3 flex items-center justify-between gap-4">
              <div>
                <p className="text-sm font-semibold text-[#1B1B1F]">Progresso dos requisitos</p>
                <p className="text-xs text-[#44474F]">
                  {fulfilledCount} de {conditions.length} condições cumpridas
                </p>
              </div>
              <span className="text-sm font-semibold text-[#315CAA]">{progress}%</span>
            </div>
            <div
              className="h-2 overflow-hidden rounded-full bg-[#E9E7EC]"
              role="progressbar"
              aria-label="Progresso dos requisitos"
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={progress}
            >
              <div className="h-full rounded-full bg-[#315CAA] transition-all" style={{ width: `${progress}%` }} />
            </div>
          </div>
        )}

        <div className="space-y-3">
          {conditions.map(({ key, fulfilled, label, description }) => {
            return (
              <div
                key={key}
                className="flex items-start gap-3 rounded-md border border-[#E9E7EC] bg-white p-4 transition-colors hover:bg-[#FAF8FD]"
              >
                <div
                  className={`mt-0.5 flex size-9 shrink-0 items-center justify-center rounded-full ${
                    fulfilled ? 'bg-success-bg text-success-foreground' : 'bg-warning-bg text-warning-foreground'
                  }`}
                >
                  {fulfilled ? <CheckCircle2 className="size-5" /> : <CircleDashed className="size-5" />}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="text-sm font-medium text-[#1B1B1F]">{label}</p>
                    <Badge
                      variant="outline"
                      className={
                        fulfilled
                          ? 'border-success bg-success-bg text-success-foreground'
                          : 'border-warning bg-warning-bg text-warning-foreground'
                      }
                    >
                      {fulfilled ? 'Cumprido' : 'Pendente'}
                    </Badge>
                  </div>
                  <p className="mt-1 text-xs text-[#44474F]">{description}</p>
                </div>
              </div>
            )
          })}
        </div>

        {typeof reason === 'string' && (
          <div className="rounded-md border border-warning bg-warning-bg p-4 text-warning-foreground">
            <p className="text-label-large">Atenção necessária</p>
            <p className="mt-1 text-body-small">{reason}</p>
          </div>
        )}

        <div className="rounded-md bg-[#F5F3F7] p-4">
          <p className="text-sm text-[#1B1B1F]">
            {eligibility?.eligible
              ? `Todas as condições foram atendidas. A Coordenação pode confirmar o agendamento de ${kindLabel[kind].toLowerCase()}.`
              : `Ainda existem condições pendentes para a confirmação de ${kindLabel[kind].toLowerCase()}.`}
          </p>
          <span className="mt-1 block text-xs text-[#44474F]">
            A aptidão é recalculada automaticamente a partir dos registros acadêmicos oficiais.
          </span>
        </div>
      </CardContent>
    </Card>
  )
}
