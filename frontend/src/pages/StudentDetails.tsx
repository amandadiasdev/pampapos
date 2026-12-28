import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { CheckCircle2, ChevronLeft, Clock, Loader2, XCircle } from 'lucide-react'

import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import MilestonesPage from '@/pages/Milestones'
import MyActivities from '@/pages/MyActivities'
import WorkPlanPage from '@/pages/WorkPlan'
import Creditos from '@/pages/Creditos'
import { fetchStudents, type Student } from '@/services/students'
import { EventChecklist } from '@/features/requirements/EventChecklist'
import { EligibilitySummary } from '@/features/requirements/EligibilitySummary'
import { confirmConclusion } from '@/features/requirements/checklistService'
import { Button } from '@/components/ui/button'
import ExaminationsPage from '@/features/examinations/ExaminationsPage'

const REGIME_LABELS: Record<string, string> = {
  regular: 'Regular',
  special: 'Especial',
}

const SITUATION_LABELS: Record<string, string> = {
  regular: 'Regular',
  in_extension: 'Em prorrogação',
  concluded: 'Concluído',
  dismissed: 'Desligado',
}

type FigmaStudentDetailTab = 'situation' | 'work-plan' | 'examinations' | 'credits' | 'pending' | 'history'

export default function StudentDetails({ fallbackStudentId }: { fallbackStudentId: string }) {
  const navigate = useNavigate()
  const { enrollment } = useParams<{ enrollment: string }>()
  const studentEnrollment = enrollment || fallbackStudentId
  const [student, setStudent] = useState<Student | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [success, setSuccess] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<FigmaStudentDetailTab>('situation')

  useEffect(() => {
    let active = true

    async function loadStudent() {
      try {
        const students = await fetchStudents('coordinator')
        const foundStudent = students.find((candidate) => candidate.enrollment === studentEnrollment) || null
        if (active) {
          setStudent(foundStudent)
        }
      } finally {
        if (active) {
          setIsLoading(false)
        }
      }
    }

    void loadStudent()
    return () => {
      active = false
    }
  }, [studentEnrollment])

  if (isLoading) {
    return (
      <main className="flex h-80 items-center justify-center">
        <Loader2 className="size-8 animate-spin text-primary" />
      </main>
    )
  }

  if (!student) {
    return (
      <main className="p-6">
        <Card className="p-4 text-muted-foreground">Discente não encontrado.</Card>
      </main>
    )
  }

  const isRegular = student.regime === 'regular'
  const tabs: { id: FigmaStudentDetailTab; label: string }[] = [
    { id: 'situation', label: 'Situação' },
    { id: 'work-plan', label: 'Plano de trabalho' },
    { id: 'examinations', label: 'Exames' },
    { id: 'credits', label: 'Créditos' },
    { id: 'pending', label: 'Pendências' },
    { id: 'history', label: 'Histórico' },
  ]

  const handleConfirmConclusion = async () => {
    setSuccess(null)
    setError(null)
    try {
      await confirmConclusion(student.enrollment)
      setStudent({ ...student, situation: 'concluded' })
      setSuccess('Conclusão confirmada com sucesso.')
    } catch (e: unknown) {
      const message = e instanceof Error ? e.message : 'Erro desconhecido.'
      setError(message)
    }
  }

  return (
    <main className="w-full space-y-4">
      <header className="flex items-center gap-2">
        <Button variant="ghost" size="icon-sm" onClick={() => navigate('/discentes')} aria-label="Voltar para discentes">
          <ChevronLeft className="size-4" />
        </Button>
        <div>
          <h1 className="text-base font-semibold text-[#1B1B1F]">{student.name}</h1>
          <p className="text-xs text-[#44474F]">
            Matrícula {student.enrollment} · {REGIME_LABELS[student.regime] ?? student.regime} · Orientador: {student.advisor_id || '-'}
          </p>
        </div>
        <div className="ml-auto">
          <Badge variant={isRegular ? 'success' : 'info'}>{SITUATION_LABELS[student.situation] ?? student.situation}</Badge>
        </div>
      </header>

      <SituationSummary student={student} />

      <Card>
        <CardHeader className="p-4">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <CardTitle>Dados acadêmicos</CardTitle>
              <CardDescription>Resumo da matrícula e vínculo de orientação.</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent className="grid gap-3 p-4 pt-0 text-sm md:grid-cols-2">
          <p><strong>Orientador:</strong> {student.advisor_id || '-'}</p>
          <p><strong>Coorientador(a):</strong> {student.co_advisor_ids.length > 0 ? student.co_advisor_ids.join(', ') : '-'}</p>
          {student.regime === 'special' && (
            <p className="md:col-span-2">
              <strong>Disciplinas isoladas:</strong>{' '}
              {student.special_course_names.length > 0 ? student.special_course_names.join(', ') : '-'}
            </p>
          )}
        </CardContent>
      </Card>

      {isRegular ? (
        <>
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
          <div className="flex overflow-x-auto border-b border-[#E9E7EC]">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={`border-b-2 px-4 py-2.5 text-sm font-medium whitespace-nowrap transition-colors ${
                  activeTab === tab.id
                    ? 'border-[#315CAA] text-[#315CAA]'
                    : 'border-transparent text-[#44474F] hover:text-[#1B1B1F]'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {activeTab === 'situation' && <SituationTab student={student} />}
          {activeTab === 'work-plan' && (
            <WorkPlanPage enrollment={student.enrollment} actorRole="coordinator" actorId="coordination" embedded />
          )}
          {activeTab === 'examinations' && (
            <ExaminationsPage
              enrollment={student.enrollment}
              role="coordinator"
              hasCoAdvisor={student.co_advisor_ids.length > 0}
            />
          )}
          {activeTab === 'credits' && <Creditos enrollment={student.enrollment} />}
          {activeTab === 'pending' && (
            <section className="space-y-4">
              <EventChecklist enrollment={student.enrollment} event="conclusion" title="Checklist de Conclusão" includeNotApplicable={true} />
              <EligibilitySummary enrollment={student.enrollment} event="conclusion" title="Elegibilidade para Conclusão" />
            </section>
          )}
          {activeTab === 'history' && (
            <section className="space-y-4">
              <MilestonesPage enrollment={student.enrollment} />
              <MyActivities
                studentId={student.enrollment}
                isAdvisor={false}
                title="Histórico de atividades"
                description="Acompanhe as atividades e o status de validação das produções registradas pelo discente."
              />
              <div className="flex justify-end">
                <Button onClick={handleConfirmConclusion} variant="default">
                  Confirmar conclusão
                </Button>
              </div>
            </section>
          )}
        </>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Discente especial</CardTitle>
            <CardDescription>
              Discente especial cursa disciplinas isoladas no PPGES e não possui plano de estudos ou orientação cadastrada.
            </CardDescription>
          </CardHeader>
        </Card>
      )}
    </main>
  )
}

function SituationSummary({ student }: { student: Student }) {
  const situationLabel = SITUATION_LABELS[student.situation] ?? student.situation
  const reasons = [
    `Situação registrada: ${situationLabel}`,
    `Regime acadêmico: ${REGIME_LABELS[student.regime] ?? student.regime}`,
    student.advisor_id ? `Orientador vinculado: ${student.advisor_id}` : 'Sem orientador vinculado',
  ]

  return (
    <div className="rounded-lg border border-[#E9E7EC] bg-[#F5F3F7] p-3">
      <div className="flex flex-wrap items-center gap-4">
        <div>
          <p className="mb-1 text-xs text-[#44474F]">Situação registrada</p>
          <Badge variant={student.situation === 'dismissed' ? 'destructive' : 'success'}>{situationLabel}</Badge>
        </div>
      </div>
      <div className="mt-2 border-t border-[#E9E7EC]/60 pt-2">
        <p className="mb-1 text-xs font-medium text-[#44474F]">Base da situação:</p>
        <ul className="space-y-0.5">
          {reasons.map((reason) => (
            <li key={reason} className="flex items-start gap-1.5 text-xs text-[#44474F]">
              <span className="mt-1 h-1 w-1 shrink-0 rounded-full bg-[#44474F]" />
              {reason}
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}

function SituationTab({ student }: { student: Student }) {
  const milestones = [
    { label: 'Plano de trabalho', status: student.regime === 'regular' ? 'Disponível' : 'Não se aplica' },
    { label: 'Créditos', status: student.regime === 'regular' ? 'Em acompanhamento' : 'Não se aplica' },
    { label: 'Exames', status: student.regime === 'regular' ? 'Em acompanhamento' : 'Não se aplica' },
    { label: 'Conclusão', status: student.situation === 'concluded' ? 'Concluído' : 'Pendente' },
  ]

  return (
    <Card>
      <CardContent className="space-y-4 p-4">
        <div className="grid gap-3 md:grid-cols-3">
          <MiniStat label="Matrícula" value={student.enrollment} color="#315CAA" />
          <MiniStat label="Regime" value={REGIME_LABELS[student.regime] ?? student.regime} color="#44474F" />
          <MiniStat label="Situação" value={SITUATION_LABELS[student.situation] ?? student.situation} color="#006D3F" />
        </div>
        <div>
          <p className="mb-2 text-xs font-semibold tracking-wide text-[#44474F] uppercase">Marcos acadêmicos</p>
          <div className="space-y-1.5">
            {milestones.map((milestone) => (
              <div key={milestone.label} className="flex items-center justify-between border-b border-[#F5F3F7] py-1.5 last:border-0">
                <div className="flex items-center gap-2.5">
                  {milestone.status === 'Pendente' ? (
                    <Clock className="size-4 text-[#855400]" />
                  ) : milestone.status === 'Não se aplica' ? (
                    <XCircle className="size-4 text-[#C5C6D0]" />
                  ) : (
                    <CheckCircle2 className="size-4 text-[#006D3F]" />
                  )}
                  <span className="text-sm text-[#1B1B1F]">{milestone.label}</span>
                </div>
                <Badge variant={milestone.status === 'Pendente' ? 'warning' : milestone.status === 'Não se aplica' ? 'neutral' : 'success'}>
                  {milestone.status}
                </Badge>
              </div>
            ))}
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

function MiniStat({ label, value, color }: { label: string; value: string; color: string }) {
  return (
    <Card className="p-4">
      <p className="text-xs text-[#44474F]">{label}</p>
      <p className="mt-1 text-lg font-bold" style={{ color }}>{value}</p>
    </Card>
  )
}
