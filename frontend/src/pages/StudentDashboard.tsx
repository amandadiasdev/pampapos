import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { Card } from '../components/ui/card'
import {
  AlertCircle,
  Award,
  Calendar,
  CheckCircle2,
  ChevronRight,
  ClipboardList,
  Eye,
  FileText,
  XCircle,
} from 'lucide-react'

type DashboardAlert = {
  type: string
  message: string
  target_url: string
}

type ProfileDashboard = {
  profile: string
  alerts: DashboardAlert[]
  indicators: Record<string, unknown>
  regime?: string
  work_plan?: Record<string, unknown> | null
  deadline_extension?: Record<string, unknown> | null
}

type StudentSummary = {
  totalCredits: number
  pendingActivities: number
  hasWorkPlan: boolean
}

async function fetchStudentSummary(studentId: string): Promise<StudentSummary> {
  let totalCredits = 0
  let pendingActivities = 0
  let hasWorkPlan = false

  try {
    const creditsRes = await fetch(`http://localhost:8000/students/${studentId}/credits`)
    if (creditsRes.ok) {
      const creditsData = await creditsRes.json()
      // API returns { total, from_courses, by_group, policy }
      if (typeof creditsData?.total === 'number') {
        totalCredits = creditsData.total
      }
    }
  } catch { /* ignore */ }

  try {
    // Productions are listed via /productions?student_id=...
    const activitiesRes = await fetch(`http://localhost:8000/productions?student_id=${studentId}`)
    if (activitiesRes.ok) {
      const list = await activitiesRes.json()
      if (Array.isArray(list)) {
        pendingActivities = list.filter((a: { status?: string }) => a.status === 'pending').length
      }
    }
  } catch { /* ignore */ }

  try {
    const planRes = await fetch(`http://localhost:8000/students/${studentId}/work-plan`)
    if (planRes.ok) {
      hasWorkPlan = true
    }
  } catch { /* ignore */ }

  return { totalCredits, pendingActivities, hasWorkPlan }
}

export default function StudentDashboard({ studentId }: { studentId: string }) {
  const [data, setData] = useState<ProfileDashboard | null>(null)
  const [summary, setSummary] = useState<StudentSummary | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function fetchAll() {
      try {
        const [dashRes, sum] = await Promise.all([
          fetch(`http://localhost:8000/dashboard/student/${studentId}`, {
            headers: { 'X-Role': 'student', 'X-Actor-Id': studentId },
          }),
          fetchStudentSummary(studentId),
        ])
        if (dashRes.ok) {
          setData(await dashRes.json())
        }
        setSummary(sum)
      } catch (err) {
        console.error(err)
      } finally {
        setLoading(false)
      }
    }
    fetchAll()
  }, [studentId])

  if (loading) {
    return <div className="p-6 text-muted-foreground">Carregando dashboard...</div>
  }

  if (!data) {
    return <div className="p-6 text-destructive">Erro ao carregar o dashboard.</div>
  }

  const isSpecial = data.regime === 'special'

  return (
    <div className="w-full space-y-5">
      {data.alerts && data.alerts.length > 0 && (
        <div className="space-y-2">
          {data.alerts.map((alert, idx) => (
            <Card key={idx} className="flex items-start gap-2.5 border border-[#E1730A] bg-[#FFDDB7]/50 p-3">
              <AlertCircle className="mt-0.5 shrink-0 text-[#855400]" size={15} />
              <div className="flex-1">
                <p className="text-sm font-semibold text-[#855400]">{alert.message}</p>
              </div>
              <Link
                to={alert.target_url}
                className="text-xs font-medium text-[#964900] underline"
              >
                Revisar
              </Link>
            </Card>
          ))}
        </div>
      )}

      {/* Special student notice */}
      {isSpecial ? (
        <Card className="border border-[#E9E7EC] bg-white p-4 text-[#44474F]">
          <p className="text-sm font-semibold text-[#1B1B1F]">Discente especial</p>
          <p className="mt-1 text-sm">
            Você está matriculado(a) em regime especial (disciplinas isoladas).
            O acesso a Plano de Estudos, Créditos, Prorrogação e Exames está disponível
            apenas para discentes regulares.
          </p>
        </Card>
      ) : (
        <>
          <AcademicSituation
            status="Regular"
            reasons={[
              `${summary?.totalCredits ?? 0}/24 créditos acumulados`,
              summary?.hasWorkPlan ? 'Plano em dia' : 'Plano de trabalho não cadastrado',
              'Qualificação agendada para 15/07/2026',
            ]}
          />

          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
            <StatCard label="Créditos acumulados" value={`${summary?.totalCredits ?? 0}/24`} sub="Faltam 2" color="#315CAA" icon={<Award size={16} />} />
            <StatCard label="Tasks pendentes" value={3} sub="No plano de trabalho" color="#E1730A" icon={<ClipboardList size={16} />} />
            <StatCard label="Atividades em validação" value={summary?.pendingActivities ?? 0} sub="Aguardando coordenação" color="#855400" icon={<FileText size={16} />} />
            <StatCard label="Dias até qualificação" value={9} sub="Agendada: 15/07/2026" color="#006D3F" icon={<Calendar size={16} />} />
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            <Card className="border border-[#E9E7EC] bg-white p-4">
              <SectionHeader
                title="Checklist - Qualificação"
                subtitle="Progresso: 4/5 itens"
                action={<Link to={`/students/${studentId}/examinations`} className="inline-flex items-center gap-1 text-xs font-medium text-[#315CAA]"><Eye size={13} /> Exames</Link>}
              />
              <div className="space-y-1.5">
                {[
                  { ok: true, label: 'Créditos mínimos totais (18 cr.)' },
                  { ok: true, label: 'Créditos mínimos em disciplinas (14 cr.)' },
                  { ok: true, label: 'Seminário de andamento realizado' },
                  { ok: false, label: 'Proficiência em língua estrangeira' },
                  { ok: true, label: 'Plano de trabalho aprovado' },
                ].map((item) => (
                  <div key={item.label} className="flex items-center gap-2.5 text-sm">
                    {item.ok ? <CheckCircle2 size={15} className="text-[#006D3F]" /> : <XCircle size={15} className="text-[#BA1A1A]" />}
                    <span className={item.ok ? 'text-[#1B1B1F]' : 'font-medium text-[#BA1A1A]'}>{item.label}</span>
                  </div>
                ))}
              </div>
              <div className="mt-3 rounded-lg bg-[#FFDAD6] p-3 text-sm text-[#BA1A1A]">
                Proficiência pendente. Regularize antes da qualificação.
              </div>
            </Card>

            <Card className="border border-[#E9E7EC] bg-white p-4">
              <SectionHeader
                title="Créditos por grupo"
                action={<Link to={`/students/${studentId}/credits`} className="inline-flex items-center gap-1 text-xs font-medium text-[#315CAA]"><Eye size={13} /> Ver</Link>}
              />
              <div className="space-y-3">
                {[
                  { label: 'Disciplinas obrigatórias', value: 8, max: 8 },
                  { label: 'Disciplinas eletivas', value: 6, max: 8 },
                  { label: 'Atividades creditáveis', value: 4, max: 4 },
                  { label: 'Produção acadêmica', value: 4, max: 4 },
                ].map((group) => (
                  <ProgressLine key={group.label} label={group.label} value={group.value} max={group.max} />
                ))}
              </div>
            </Card>
          </div>

          <Card className="border border-[#E9E7EC] bg-white p-4">
            <SectionHeader
              title="Tasks recentes do plano"
              subtitle="Etapa atual: Desenvolvimento"
              action={<Link to={`/students/${studentId}/work-plan`} className="inline-flex items-center gap-1 text-xs font-medium text-[#315CAA]"><ChevronRight size={13} /> Ver plano</Link>}
            />
            <div className="space-y-1.5">
              {[
                { label: 'Revisão bibliográfica Capítulo 3', status: 'Pendente', deadline: '30/07/2026' },
                { label: 'Experimento comparativo (Baseline A)', status: 'Aguardando revisão', deadline: '15/07/2026' },
                { label: 'Relatório de andamento semestral', status: 'Pendente', deadline: '31/07/2026' },
              ].map((task) => (
                <div key={task.label} className="flex items-center justify-between border-b border-[#F5F3F7] py-2 last:border-0">
                  <div className="flex items-center gap-2.5">
                    <div className={`h-1.5 w-1.5 shrink-0 rounded-full ${task.status === 'Aguardando revisão' ? 'bg-[#E1730A]' : 'bg-[#C5C6D0]'}`} />
                    <span className="text-sm text-[#1B1B1F]">{task.label}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-[#44474F]">{task.deadline}</span>
                    <BadgeLike variant={task.status === 'Aguardando revisão' ? 'orange' : 'muted'}>{task.status}</BadgeLike>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </>
      )}
    </div>
  )
}

function AcademicSituation({ status, reasons }: { status: string; reasons: string[] }) {
  return (
    <div className="rounded-lg border border-[#E9E7EC] bg-[#F5F3F7] p-3">
      <div className="flex flex-wrap items-center gap-4">
        <div>
          <p className="mb-1 text-xs text-[#44474F]">Situação acadêmica</p>
          <BadgeLike variant="success">{status}</BadgeLike>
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

function StatCard({ label, value, sub, color, icon }: { label: string; value: string | number; sub: string; color: string; icon: ReactNode }) {
  return (
    <Card className="border border-[#E9E7EC] bg-white p-4">
      <div className="flex items-start justify-between">
        <div>
          <p className="mb-1 text-xs text-[#44474F]">{label}</p>
          <p className="text-2xl font-bold" style={{ color }}>{value}</p>
          <p className="mt-1 text-xs text-[#44474F]">{sub}</p>
        </div>
        <div className="flex h-8 w-8 items-center justify-center rounded-lg" style={{ backgroundColor: `${color}18`, color }}>
          {icon}
        </div>
      </div>
    </Card>
  )
}

function SectionHeader({ title, subtitle, action }: { title: string; subtitle?: string; action?: ReactNode }) {
  return (
    <div className="mb-4 flex items-start justify-between">
      <div>
        <h2 className="text-sm font-semibold text-[#1B1B1F]">{title}</h2>
        {subtitle && <p className="mt-0.5 text-xs text-[#44474F]">{subtitle}</p>}
      </div>
      {action}
    </div>
  )
}

function ProgressLine({ label, value, max }: { label: string; value: number; max: number }) {
  const percent = Math.min(100, Math.round((value / max) * 100))
  return (
    <div>
      <div className="mb-1 flex justify-between text-xs">
        <span className="text-[#44474F]">{label}</span>
        <span className="font-medium text-[#1B1B1F]">{value}/{max}</span>
      </div>
      <div className="flex items-center gap-2">
        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-[#E9E7EC]">
          <div className="h-full rounded-full" style={{ width: `${percent}%`, backgroundColor: value >= max ? '#006D3F' : '#315CAA' }} />
        </div>
        <span className="w-8 text-right text-xs text-[#44474F]">{percent}%</span>
      </div>
    </div>
  )
}

function BadgeLike({ variant, children }: { variant: 'success' | 'muted' | 'orange'; children: ReactNode }) {
  const styles = {
    success: 'bg-[#D6FDE9] text-[#006D3F]',
    muted: 'bg-[#F5F3F7] text-[#44474F]',
    orange: 'bg-[#FFDCC6] text-[#964900]',
  }
  return <span className={`inline-flex items-center rounded px-2 py-0.5 text-xs font-medium ${styles[variant]}`}>{children}</span>
}
