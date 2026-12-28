import { useEffect, useState, type ReactNode } from 'react'
import { CheckCircle2, CircleDashed, Clock } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent } from '@/components/ui/card'
import ExaminationChecklistPage from './ExaminationChecklistPage'
import ExaminationResultPage from './ExaminationResultPage'
import ExaminationSchedulePage from './ExaminationSchedulePage'
import ExaminingBoardPage from './ExaminingBoardPage'
import FinalVersionPage from './FinalVersionPage'
import { fetchExaminationSummary } from './examinationService'
import type { ExaminationKind, ExaminationSummary, ExaminationSummaryStatus, StudentExaminationSummary } from './examinationTypes'

interface Props {
  enrollment: string
  role: 'advisor' | 'coordinator' | 'student'
  hasCoAdvisor?: boolean
}

type Step = 'summary' | 'checklist' | 'schedule' | 'board' | 'result' | 'final-version'

const steps: { id: Step; label: string; defenseOnly?: boolean }[] = [
  { id: 'summary', label: 'Resumo' },
  { id: 'checklist', label: 'Aptidão' },
  { id: 'schedule', label: 'Agendamento' },
  { id: 'board', label: 'Banca' },
  { id: 'result', label: 'Resultado' },
  { id: 'final-version', label: 'Versão final', defenseOnly: true },
]

export default function ExaminationsPage({ enrollment, role, hasCoAdvisor = false }: Props) {
  const [kind, setKind] = useState<ExaminationKind>('qualification')
  const [step, setStep] = useState<Step>('summary')

  const visibleSteps = steps.filter((s) => !s.defenseOnly || kind === 'defense')

  return (
    <div className="space-y-4">
      <div className="flex gap-2">
        {(['qualification', 'defense'] as ExaminationKind[]).map((k) => (
          <button
            key={k}
            onClick={() => {
              setKind(k)
              setStep('summary')
            }}
            className={`rounded-md px-3 py-1.5 text-sm transition ${
              kind === k
                ? 'bg-[#D8E2FF] font-medium text-[#0F4491]'
                : 'text-[#44474F] hover:bg-[#F5F3F7] hover:text-[#1B1B1F]'
            }`}
          >
            {k === 'qualification' ? 'Qualificações' : 'Defesas'}
          </button>
        ))}
      </div>

      <div className="flex gap-2 flex-wrap">
        {visibleSteps.map((s) => (
          <button
            key={s.id}
            onClick={() => setStep(s.id)}
            className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
              step === s.id
                ? 'bg-[#315CAA] text-white'
                : 'border border-[#C5C6D0] text-[#1B1B1F] hover:bg-[#F5F3F7]'
            }`}
          >
            {s.label}
          </button>
        ))}
      </div>

      <Card className="border border-[#E9E7EC] bg-white">
        <CardContent className="p-4">
          {step === 'summary' && <ExaminationSummaryPanel enrollment={enrollment} />}
          {step === 'checklist' && <ExaminationChecklistPage enrollment={enrollment} kind={kind} />}
          {step === 'schedule' && <ExaminationSchedulePage enrollment={enrollment} kind={kind} role={role} />}
          {step === 'board' && (
            <ExaminingBoardPage
              enrollment={enrollment}
              kind={kind}
              role={role}
              hasCoAdvisor={hasCoAdvisor}
            />
          )}
          {step === 'result' && <ExaminationResultPage enrollment={enrollment} kind={kind} role={role} />}
          {step === 'final-version' && kind === 'defense' && (
            <FinalVersionPage enrollment={enrollment} role={role} />
          )}
        </CardContent>
      </Card>
    </div>
  )
}

const kindLabel: Record<ExaminationKind, string> = {
  qualification: 'Qualificação',
  defense: 'Defesa',
}

const statusLabel: Record<ExaminationSummaryStatus, string> = {
  not_started: 'Não iniciado',
  pending: 'Com pendências',
  completed: 'Concluído',
}

const statusIcon: Record<ExaminationSummaryStatus, () => ReactNode> = {
  not_started: () => <CircleDashed className="size-4" />,
  pending: () => <Clock className="size-4" />,
  completed: () => <CheckCircle2 className="size-4" />,
}

function ExaminationSummaryPanel({ enrollment }: { enrollment: string }) {
  const [summary, setSummary] = useState<StudentExaminationSummary | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    fetchExaminationSummary(enrollment)
      .then((payload) => {
        if (active) setSummary(payload)
      })
      .catch((loadError) => {
        if (active) setError(loadError instanceof Error ? loadError.message : String(loadError))
      })
    return () => {
      active = false
    }
  }, [enrollment])

  if (error) return <p className="text-body-medium text-destructive">{error}</p>
  if (!summary) return <p className="text-body-medium text-muted-foreground">Carregando resumo...</p>

  return (
    <div className="space-y-4">
      {summary.examinations.map((examination) => (
        <ExaminationSummarySection key={examination.kind} examination={examination} />
      ))}
    </div>
  )
}

function ExaminationSummarySection({ examination }: { examination: ExaminationSummary }) {
  const latestSchedule = examination.latest_schedule
  const latestResult = examination.latest_result

  return (
    <section className="space-y-3 rounded-lg border border-[#E9E7EC] bg-white p-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3 className="text-sm font-semibold text-[#1B1B1F]">{kindLabel[examination.kind]}</h3>
          <p className="text-xs text-[#44474F]">
            {latestSchedule ? `${latestSchedule.title} · ${formatDateTime(latestSchedule.scheduled_at)}` : 'Sem agendamento registrado.'}
          </p>
        </div>
        <Badge className={examination.status === 'completed' ? 'bg-success-bg text-success-foreground' : 'border-warning bg-warning-bg text-warning-foreground'}>
          {statusIcon[examination.status]()}
          {statusLabel[examination.status]}
        </Badge>
      </div>

      <div className="grid gap-3 text-xs md:grid-cols-4">
        <SummaryMetric label="Agendamentos" value={String(examination.schedules.length)} />
        <SummaryMetric label="Bancas" value={String(examination.boards.length)} />
        <SummaryMetric label="Resultados" value={String(examination.results.length)} />
        <SummaryMetric label="Último resultado" value={formatResult(latestResult?.result)} />
      </div>

      {examination.kind === 'defense' && (
        <p className="text-body-small text-muted-foreground">
          Versão final: {examination.final_version ? `entregue em ${formatDateTime(examination.final_version.delivered_at)}` : 'pendente'}
        </p>
      )}

      {examination.pending_actions.length > 0 && (
        <div className="space-y-2">
          <p className="text-label-medium text-muted-foreground">Próximas ações</p>
          <ul className="space-y-1 text-body-small text-foreground">
            {examination.pending_actions.map((action) => (
              <li key={action}>{action}</li>
            ))}
          </ul>
        </div>
      )}
    </section>
  )
}

function SummaryMetric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md bg-[#F5F3F7] p-3">
      <p className="text-xs text-[#44474F]">{label}</p>
      <p className="text-sm font-semibold text-[#1B1B1F]">{value}</p>
    </div>
  )
}

function formatResult(result: string | undefined): string {
  if (result === 'approved') return 'Aprovada'
  if (result === 'not_approved') return 'Reprovada'
  return '-'
}

function formatDateTime(value: string): string {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString('pt-BR')
}
