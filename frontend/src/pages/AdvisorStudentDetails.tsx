import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { AlertCircle, CalendarCheck, ClipboardList, GraduationCap, Loader2, XCircle } from 'lucide-react'

import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import ExaminationsPage from '@/features/examinations/ExaminationsPage'
import { fetchAdvisors, fetchAdvisorDashboard, type Advisor, type AdvisorDashboardAdvisee } from '@/services/advisors'
import { getDefenseEligibility, type DefenseEligibilityResult } from '@/services/defense'
import { fetchStudents, type Student } from '@/services/students'
import MilestonesPage from '@/pages/Milestones'
import WorkPlanPage from '@/pages/WorkPlan'

type AdvisorStudentTab =
  | 'work-plan'
  | 'milestones'
  | 'examinations'
  | 'pending'

const SITUATION_LABELS: Record<string, string> = {
  regular: 'Regular',
  in_extension: 'Em Prorrogação',
  concluded: 'Concluído',
  dismissed: 'Desligado',
}

const SITUATION_BADGES: Record<string, 'success' | 'warning' | 'info' | 'destructive'> = {
  regular: 'success',
  in_extension: 'warning',
  concluded: 'info',
  dismissed: 'destructive',
}

export default function AdvisorStudentDetails({ actorId }: { actorId: string }) {
  const navigate = useNavigate()
  const { enrollment } = useParams<{ enrollment: string }>()
  const [student, setStudent] = useState<Student | null>(null)
  const [advisors, setAdvisors] = useState<Advisor[]>([])
  const [defenseEligibility, setDefenseEligibility] = useState<DefenseEligibilityResult | null>(null)
  const [adviseeSummary, setAdviseeSummary] = useState<AdvisorDashboardAdvisee | null>(null)
  const [activeTab, setActiveTab] = useState<AdvisorStudentTab>('work-plan')
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    let active = true

    async function loadStudent() {
      try {
        const advisorData = await fetchAdvisors()
        const currentAdvisor = resolveAdvisor(advisorData, actorId)
        const studentData = await fetchStudents('advisor', actorId, currentAdvisor?.advisor_id)
        const foundStudent = studentData.find((candidate) => candidate.enrollment === enrollment) || null
        const [eligibility, dashboard] = await Promise.all([
          foundStudent ? getDefenseEligibility(foundStudent.enrollment).catch(() => null) : null,
          currentAdvisor ? fetchAdvisorDashboard(currentAdvisor.advisor_id).catch(() => null) : null,
        ])
        if (active) {
          setAdvisors(advisorData)
          setStudent(foundStudent)
          setDefenseEligibility(eligibility)
          setAdviseeSummary(
            dashboard?.advisees.find((advisee) => advisee.student_id === foundStudent?.enrollment) ?? null,
          )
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
  }, [actorId, enrollment])

  if (isLoading) {
    return (
      <main className="flex h-80 items-center justify-center">
        <Loader2 className="size-8 animate-spin text-primary" />
      </main>
    )
  }

  if (!student) {
    return (
      <main className="w-full space-y-4 p-6">
        <Button variant="ghost" onClick={() => navigate('/discentes')}>Voltar</Button>
        <Card className="p-4 text-muted-foreground">Orientando não encontrado.</Card>
      </main>
    )
  }

  const advisorActorId = resolveAdvisor(advisors, actorId)?.advisor_id ?? actorId
  const tabs: { id: AdvisorStudentTab; label: string; icon: ReactNode }[] = [
    { id: 'work-plan', label: 'Plano de estudos', icon: <ClipboardList className="size-4" /> },
    { id: 'milestones', label: 'Marcos alcançados', icon: <CalendarCheck className="size-4" /> },
    { id: 'examinations', label: 'Exames', icon: <GraduationCap className="size-4" /> },
    { id: 'pending', label: 'Pendências', icon: <XCircle className="size-4" /> },
  ]

  return (
    <main className="w-full space-y-4">
      <Button variant="ghost" onClick={() => navigate('/discentes')}>Voltar para orientandos</Button>

      <Card className="overflow-hidden">
        <CardHeader className="p-4">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <CardTitle>{student.name}</CardTitle>
              <CardDescription>Matrícula {student.enrollment}</CardDescription>
            </div>
            <div className="flex flex-wrap gap-2">
              <Badge variant={SITUATION_BADGES[student.situation] ?? 'default'}>
                {SITUATION_LABELS[student.situation] ?? student.situation}
              </Badge>
              {adviseeSummary && <InferredSituationBadge situation={adviseeSummary.inferred_situation} />}
              {defenseEligibility && (
                <Badge variant={defenseEligibility.eligible ? 'success' : 'warning'}>
                  {defenseEligibility.eligible ? 'Apto à defesa' : 'Não apto à defesa'}
                </Badge>
              )}
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-4 p-4 pt-0">
          <div className="grid gap-2 text-sm md:grid-cols-2">
            <p><strong>Orientador:</strong> {student.advisor_id ? advisorName(student.advisor_id, advisors) : '-'}</p>
            <p><strong>Coorientador(a):</strong> {formatCoAdvisors(student, advisors)}</p>
          </div>
          <div className="flex overflow-x-auto border-b border-[#E9E7EC]">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={`inline-flex items-center gap-1.5 border-b-2 px-4 py-2.5 text-sm font-medium whitespace-nowrap transition-colors ${
                  activeTab === tab.id
                    ? 'border-[#315CAA] text-[#315CAA]'
                    : 'border-transparent text-[#44474F] hover:text-[#1B1B1F]'
                }`}
              >
                {tab.icon}
                {tab.label}
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      {activeTab === 'work-plan' && (
        student.regime === 'regular' ? (
          <WorkPlanPage enrollment={student.enrollment} actorRole="advisor" actorId={advisorActorId} />
        ) : (
          <Card>
            <CardHeader>
              <CardTitle>Discente especial</CardTitle>
              <CardDescription>
                Discente especial cursa disciplinas isoladas no PPGES e não possui plano de estudos.
              </CardDescription>
            </CardHeader>
          </Card>
        )
      )}
      {activeTab === 'milestones' && <MilestonesPage enrollment={student.enrollment} />}
      {activeTab === 'examinations' && (
        <ExaminationsPage
          enrollment={student.enrollment}
          role="advisor"
          hasCoAdvisor={student.co_advisor_ids.length > 0}
        />
      )}
      {activeTab === 'pending' && (
        <Card>
          <CardHeader>
            <CardTitle>Pendências</CardTitle>
            <CardDescription>Pendências acadêmicas da matrícula {student.enrollment}.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {adviseeSummary?.reasons.length ? (
              adviseeSummary.reasons.map((reason) => (
                <div key={`${reason.code}-${reason.message}`} className="flex items-start justify-between gap-3 rounded-lg border border-[#E1730A]/40 bg-[#FFDDB7]/50 p-3">
                  <div className="flex items-start gap-2.5">
                    <AlertCircle className="mt-0.5 size-4 shrink-0 text-[#855400]" />
                    <div>
                      <p className="text-sm font-semibold text-[#855400]">{reason.message}</p>
                      <p className="text-xs text-[#964900]">{reasonLabel(reason.code)}</p>
                    </div>
                  </div>
                  <Button size="sm" variant="outline" onClick={() => setActiveTab(tabForReason(reason.code))}>
                    Revisar
                  </Button>
                </div>
              ))
            ) : (
              <p className="text-body-medium text-muted-foreground">Nenhuma pendência automática disponível para esta discente.</p>
            )}
            {defenseEligibility && !defenseEligibility.eligible && (
              <div className="rounded-lg border border-[#E9E7EC] bg-white p-3">
                <p className="text-sm font-semibold text-[#1B1B1F]">Aptidão à defesa</p>
                <p className="mt-1 text-xs text-[#44474F]">A discente ainda não cumpre todos os requisitos para defesa.</p>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </main>
  )
}

function resolveAdvisor(advisors: Advisor[], actorId: string): Advisor | undefined {
  const normalizedActorId = actorId.trim().toLowerCase()
  const advisor =
    advisors.find((candidate) => candidate.email.toLowerCase() === normalizedActorId) ??
    advisors.find((candidate) => candidate.advisor_id === actorId) ??
    advisors[0]
  return advisor
}

function InferredSituationBadge({ situation }: { situation: string }) {
  const labels: Record<string, string> = {
    regular: 'Inferida: regular',
    at_risk: 'Inferida: em risco',
    in_defense_phase: 'Inferida: fase de defesa',
    concluded: 'Inferida: concluída',
    dismissed: 'Inferida: desligada',
  }
  const variants: Record<string, 'success' | 'warning' | 'info' | 'destructive' | 'neutral'> = {
    regular: 'success',
    at_risk: 'destructive',
    in_defense_phase: 'info',
    concluded: 'success',
    dismissed: 'neutral',
  }
  return <Badge variant={variants[situation] ?? 'neutral'}>{labels[situation] ?? `Inferida: ${situation}`}</Badge>
}

function reasonLabel(code: string): string {
  const labels: Record<string, string> = {
    deadline_near: 'Prazo próximo ou vencido.',
    task_delayed: 'Tarefa do plano precisa de revisão.',
    checklist_pending: 'Checklist acadêmico incompleto.',
    exam_pending: 'Exame precisa de ação.',
  }
  return labels[code] ?? 'Pendência acadêmica detectada.'
}

function tabForReason(code: string): AdvisorStudentTab {
  if (code === 'exam_pending') {
    return 'examinations'
  }
  if (code === 'deadline_near' || code === 'checklist_pending') {
    return 'milestones'
  }
  return 'work-plan'
}

function advisorName(advisorId: string, advisors: Advisor[]): string {
  const advisor = advisors.find((candidate) => candidate.advisor_id === advisorId)
  return advisor?.name ?? advisorId
}

function formatCoAdvisors(student: Student, advisors: Advisor[]): string {
  if (student.co_advisor_ids.length === 0) {
    return '-'
  }
  return student.co_advisor_ids.map((coAdvisorId) => advisorName(coAdvisorId, advisors)).join(', ')
}
