import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { AlertCircle, CalendarCheck, CheckCircle2, ClipboardList, GraduationCap, Loader2, Microscope, Users } from 'lucide-react'
import { Link } from 'react-router-dom'

import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { fetchAdvisors, fetchAdvisorDashboard, type AdvisorDashboardAdvisee } from '@/services/advisors'
import { fetchStudentTasks } from '@/services/workPlans'

type DashboardStats = {
  students: number
  defenseReady: number
  qualified: number
  atRisk: number
}

type TaskReviewItem = {
  studentId: string
  studentName: string
  taskTitle: string
}

export default function AdvisorDashboard({ actorId }: { actorId: string }) {
  const [stats, setStats] = useState<DashboardStats>({ students: 0, defenseReady: 0, qualified: 0, atRisk: 0 })
  const [advisees, setAdvisees] = useState<AdvisorDashboardAdvisee[]>([])
  const [taskReviews, setTaskReviews] = useState<TaskReviewItem[]>([])
  const [alerts, setAlerts] = useState<{ message: string; target_url: string }[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true

    async function loadDashboard() {
      try {
        const advisors = await fetchAdvisors()
        const advisor = resolveAdvisor(advisors, actorId)
        if (!advisor) throw new Error('Orientador não encontrado.')

        const [dashboard, profileDashboard] = await Promise.all([
          fetchAdvisorDashboard(advisor.advisor_id),
          fetch(`http://localhost:8000/dashboard/advisor/${advisor.advisor_id}`, {
            headers: { 'X-Role': 'advisor', 'X-Actor-Id': advisor.advisor_id },
          })
            .then((response) => (response.ok ? response.json() : null))
            .catch(() => null),
        ])

        const taskReviewRows = await loadTaskReviews(dashboard.advisees)

        if (active) {
          if (profileDashboard?.alerts) setAlerts(profileDashboard.alerts)
          setAdvisees(dashboard.advisees)
          setTaskReviews(taskReviewRows)
          setStats({
            students: dashboard.advisees.length,
            defenseReady: dashboard.advisees.filter((a) => a.secondary_states.includes('defense_eligible')).length,
            qualified: dashboard.advisees.filter((a) => a.secondary_states.includes('qualified')).length,
            atRisk: dashboard.advisees.filter((a) => a.inferred_situation === 'at_risk').length,
          })
          setError(null)
        }
      } catch (caught: unknown) {
        if (active) {
          setError(caught instanceof Error ? caught.message : 'Não foi possível carregar o painel.')
        }
      } finally {
        if (active) {
          setIsLoading(false)
        }
      }
    }

    void loadDashboard()
    return () => {
      active = false
    }
  }, [actorId])

  return (
    <main className="w-full space-y-5">
      {error && <Alert variant="destructive"><AlertDescription>{error}</AlertDescription></Alert>}

          {isLoading ? (
        <div className="flex h-64 items-center justify-center">
          <Loader2 className="size-8 animate-spin text-primary" />
        </div>
      ) : (
        <>
          <section className="grid grid-cols-2 gap-3 md:grid-cols-4">
            <StatCard title="Orientandos ativos" value={stats.students} color="#315CAA" icon={<Users className="size-4" />} />
            <StatCard title="Aptos à defesa" value={stats.defenseReady} color="#006D3F" icon={<GraduationCap className="size-4" />} />
            <StatCard title="Qualificados" value={stats.qualified} color="#855400" icon={<CalendarCheck className="size-4" />} />
            <StatCard title="Em risco" value={stats.atRisk} color="#BA1A1A" icon={<AlertCircle className="size-4" />} />
          </section>

          <section className="grid gap-4 md:grid-cols-2">
            <PriorityCard
              title="Tarefas aguardando revisão"
              description="Orientandas com tarefas ou etapas que pedem ação do orientador."
              icon={<ClipboardList className="size-4" />}
              advisees={taskReviews.map((item) => ({
                student_id: item.studentId,
                name: item.studentName,
                registered_situation: '',
                inferred_situation: '',
                secondary_states: [],
                priority: 0,
                next_action_url: '',
                reasons: [{ code: 'task_delayed', message: item.taskTitle, target_url: '' }],
              }))}
              emptyText="Nenhuma tarefa aguardando revisão."
            />
            <PriorityCard
              title="Exames pendentes"
              description="Qualificação ou defesa que precisa de revisão no fluxo de exames."
              icon={<Microscope className="size-4" />}
              advisees={advisees.filter((advisee) => hasReason(advisee, 'exam_pending'))}
              emptyText="Nenhum exame pendente."
            />
          </section>

          {alerts.length > 0 && (
            <Card className="border border-[#E1730A] bg-[#FFDDB7]/50 p-3">
              <CardContent className="space-y-2 p-0">
                {alerts.map((alert, idx) => (
                  <div key={idx} className="flex items-start justify-between gap-3">
                    <p className="text-sm font-semibold text-[#855400]">{alert.message}</p>
                    <a href={alert.target_url} className="text-xs font-medium text-[#964900] underline">Revisar</a>
                  </div>
                ))}
              </CardContent>
            </Card>
          )}

          <Card className="border border-[#E9E7EC] bg-white">
            <CardHeader className="p-4">
              <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Orientandos</CardTitle>
              <CardDescription className="text-xs text-[#44474F]">Priorizados por risco acadêmico e prazos próximos.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-2 p-4 pt-0">
              {advisees.length === 0 ? (
                <p className="text-body-medium text-muted-foreground">Nenhuma orientanda encontrada.</p>
              ) : (
                advisees.map((advisee) => (
                  <div key={advisee.student_id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-[#E9E7EC] p-3 hover:border-[#315CAA]">
                    <div>
                      <p className="text-sm font-medium text-[#1B1B1F]">{advisee.name}</p>
                      <p className="font-mono text-xs text-[#44474F]">Matrícula {advisee.student_id}</p>
                      <div className="mt-2 flex flex-wrap gap-2">
                        <SituationBadge situation={advisee.inferred_situation} />
                        {advisee.secondary_states.includes('defense_eligible') && <Badge variant="success">Apta à defesa</Badge>}
                        {advisee.reasons.map((reason, idx) => (
                          <Badge key={idx} variant="secondary">{reason.message}</Badge>
                        ))}
                      </div>
                    </div>
                    <div>
                      <Button asChild size="sm">
                        <Link to={`/orientandos/${advisee.student_id}`}>Revisar</Link>
                      </Button>
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </>
      )}
    </main>
  )
}

function resolveAdvisor(advisors: { advisor_id: string; email: string }[], actorId: string) {
  const normalizedActorId = actorId.trim().toLowerCase()
  const resolvedAdvisor =
    advisors.find((candidate) => candidate.email.toLowerCase() === normalizedActorId) ??
    advisors.find((candidate) => candidate.advisor_id === actorId) ??
    advisors[0]
  return resolvedAdvisor
}

function hasReason(advisee: AdvisorDashboardAdvisee, code: string): boolean {
  return advisee.reasons.some((reason) => reason.code === code)
}

async function loadTaskReviews(advisees: AdvisorDashboardAdvisee[]): Promise<TaskReviewItem[]> {
  const taskGroups = await Promise.all(
    advisees.map(async (advisee) => {
      const tasks = await fetchStudentTasks(advisee.student_id).catch(() => [])
      const reviewTasks = tasks
        .filter((task) => task.status === 'reported_done')
        .map((task) => ({
          studentId: advisee.student_id,
          studentName: advisee.name,
          taskTitle: task.title,
        }))
      return reviewTasks
    }),
  )
  return taskGroups.flat()
}

function SituationBadge({ situation }: { situation: string }) {
  const labels: Record<string, string> = {
    regular: 'Regular',
    at_risk: 'Em risco',
    in_extension: 'Em prorrogação',
    in_defense_phase: 'Fase de defesa',
    concluded: 'Concluída',
    dismissed: 'Desligada',
  }
  const variants: Record<string, 'success' | 'warning' | 'info' | 'destructive' | 'neutral'> = {
    regular: 'success',
    at_risk: 'destructive',
    in_extension: 'warning',
    in_defense_phase: 'info',
    concluded: 'success',
    dismissed: 'neutral',
  }
  return <Badge variant={variants[situation] ?? 'neutral'}>{labels[situation] ?? situation}</Badge>
}

function PriorityCard({
  title,
  description,
  icon,
  advisees,
  emptyText,
}: {
  title: string
  description: string
  icon: ReactNode
  advisees: AdvisorDashboardAdvisee[]
  emptyText: string
}) {
  return (
    <Card className="border border-[#E9E7EC] bg-white">
      <CardHeader className="p-4">
        <CardTitle className="flex items-center gap-2 text-sm font-semibold text-[#1B1B1F]">
          {icon}
          {title}
        </CardTitle>
        <CardDescription className="text-xs text-[#44474F]">{description}</CardDescription>
      </CardHeader>
      <CardContent className="space-y-2 p-4 pt-0">
        {advisees.length === 0 ? (
          <p className="text-sm text-[#44474F]">{emptyText}</p>
        ) : (
          advisees.slice(0, 3).map((advisee) => (
            <Link key={`${title}-${advisee.student_id}`} to={`/orientandos/${advisee.student_id}`} className="flex items-center justify-between gap-3 rounded-lg border border-[#F5F3F7] p-2.5 hover:border-[#315CAA]">
              <div>
                <p className="text-sm font-medium text-[#1B1B1F]">{advisee.name}</p>
                <p className="text-xs text-[#44474F]">{advisee.reasons[0]?.message ?? 'Revisão necessária'}</p>
              </div>
              <CheckCircle2 className="size-4 text-[#315CAA]" />
            </Link>
          ))
        )}
      </CardContent>
    </Card>
  )
}

function StatCard({ title, value, color, icon }: { title: string; value: number; color: string; icon: ReactNode }) {
  return (
    <Card className="border border-[#E9E7EC] bg-white">
      <CardContent className="flex items-start justify-between p-4">
        <div>
          <p className="text-xs text-[#44474F]">{title}</p>
          <p className="text-2xl font-bold" style={{ color }}>{value}</p>
        </div>
        <div className="flex h-8 w-8 items-center justify-center rounded-lg" style={{ backgroundColor: `${color}18`, color }}>
          {icon}
        </div>
      </CardContent>
    </Card>
  )
}
