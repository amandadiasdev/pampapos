import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { Card } from '../components/ui/card'
import { AlertTriangle, Calendar, ChevronRight, ClipboardList, Eye, GraduationCap, Microscope } from 'lucide-react'
import { Link } from 'react-router-dom'

type DashboardAlert = {
  type: string
  message: string
  target_url: string
}

type ProfileDashboard = {
  profile: string
  alerts: DashboardAlert[]
  indicators: {
    students_by_situation?: Record<string, number>
    students_by_advisor?: Record<string, number>
    at_risk_students?: number
    pending_validations?: number
    pending_examinations?: number
    reports?: DashboardReport[]
  }
}

type DashboardReport = {
  code: string
  title: string
  target_url: string
}

export default function CoordinationDashboard() {
  const [data, setData] = useState<ProfileDashboard | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function fetchDashboard() {
      try {
        const response = await fetch('http://localhost:8000/dashboard/coordination', {
          headers: {
            'X-Role': 'coordination',
          }
        })
        if (response.ok) {
          const json = await response.json()
          setData(json)
        }
      } catch (err) {
        console.error(err)
      } finally {
        setLoading(false)
      }
    }
    fetchDashboard()
  }, [])

  if (loading) {
    return <div className="p-6">Carregando dashboard...</div>
  }

  if (!data) {
    return <div className="p-6">Erro ao carregar o dashboard.</div>
  }

  const pendingValidations = data.indicators.pending_validations || 0
  const pendingExaminations = data.indicators.pending_examinations || 0
  const studentsBySituation = data.indicators.students_by_situation || {}
  const studentsByAdvisor = data.indicators.students_by_advisor || {}
  const atRiskStudents = data.indicators.at_risk_students || 0
  const reports = data.indicators.reports || []
  const totalStudents = Object.values(studentsBySituation).reduce((total, value) => total + value, 0)
  const advisorCount = Object.keys(studentsByAdvisor).length
  const situationRows = [
    { label: 'Regular', value: studentsBySituation.regular ?? 0, color: '#006D3F' },
    { label: 'Em prorrogação', value: studentsBySituation.in_extension ?? 0, color: '#855400' },
    { label: 'Em risco', value: atRiskStudents, color: '#BA1A1A' },
    { label: 'Concluído', value: studentsBySituation.concluded ?? 0, color: '#315CAA' },
  ].filter((row) => row.value > 0)

  return (
    <div className="w-full space-y-5">
      {atRiskStudents > 0 && (
        <div className="flex items-start gap-2.5 rounded-lg border border-[#E1730A] bg-[#FFDDB7]/50 p-3">
          <AlertTriangle size={15} className="mt-0.5 shrink-0 text-[#964900]" />
          <div className="flex-1">
            <p className="text-sm font-semibold text-[#855400]">
              {atRiskStudents} discente{atRiskStudents === 1 ? '' : 's'} precisam de atenção
            </p>
            <p className="mt-0.5 text-xs text-[#964900]">
              Há pendências acadêmicas que exigem revisão. <Link to="/discentes" className="font-medium underline">Revisar</Link>
            </p>
          </div>
        </div>
      )}

      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <StatCard label="Discentes ativos" value={totalStudents} sub={`${atRiskStudents} em risco`} color="#315CAA" icon={<GraduationCap size={16} />} to="/discentes" />
        <StatCard label="Validações pendentes" value={pendingValidations} sub="Atividades creditáveis" color="#E1730A" icon={<ClipboardList size={16} />} to="/validar" />
        <StatCard label="Pendências acadêmicas" value={atRiskStudents} sub="Exigem revisão" color="#855400" icon={<AlertTriangle size={16} />} to="/discentes" />
        <StatCard label="Prorrogações ativas" value={studentsBySituation.in_extension ?? 0} sub="Em andamento" color="#006D3F" icon={<Calendar size={16} />} to="/deadline-extensions" />
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card className="border border-[#E9E7EC] bg-white p-4">
          <SectionHeader title="Situação dos discentes" subtitle="Resumo acadêmico do programa" action={<Link to="/discentes" className="inline-flex items-center gap-1 text-xs font-medium text-[#315CAA]"><Eye size={13} /> Ver todos</Link>} />
          <div className="space-y-2.5">
            {situationRows.map((row) => (
              <ProgressLine key={row.label} label={row.label} value={row.value} max={Math.max(totalStudents, 1)} color={row.color} />
            ))}
          </div>
        </Card>

        <Card className="border border-[#E9E7EC] bg-white p-4">
          <SectionHeader title="Discentes que precisam de atenção" subtitle="Pendências acadêmicas em aberto" />
          <div className="space-y-2">
            {atRiskStudents === 0 ? (
              <p className="text-sm text-[#44474F]">Nenhum discente em risco no momento.</p>
            ) : (
              data.alerts.slice(0, Math.max(atRiskStudents, 1)).map((alert, index) => (
                <Link key={`${alert.message}-${index}`} to={alert.target_url} className="block rounded-lg border border-[#f5c0be] bg-[#FFDAD6] p-2.5 transition-colors hover:bg-[#f5c0be]/50">
                  <div className="mb-1 flex items-center justify-between">
                    <p className="text-sm font-medium text-[#1B1B1F]">Discente com pendência</p>
                    <BadgeLike variant="warning">Pendente</BadgeLike>
                  </div>
                  <p className="text-xs text-[#BA1A1A]">{alert.message}</p>
                  <p className="text-xs text-[#44474F]">Revisão acadêmica necessária</p>
                </Link>
              ))
            )}
          </div>
        </Card>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card className="border border-[#E9E7EC] bg-white p-4">
          <SectionHeader title="Validações pendentes" action={<Link to="/validar" className="inline-flex items-center gap-1 text-xs font-medium text-[#315CAA]"><ChevronRight size={13} /></Link>} />
          <div className="space-y-2">
            {[...Array(Math.max(pendingValidations, 1)).keys()].slice(0, 3).map((index) => (
              <div key={index} className="flex items-center justify-between border-b border-[#F5F3F7] py-1.5 last:border-0">
                <div>
                  <p className="text-sm text-[#1B1B1F]">Atividade creditável</p>
                  <p className="text-xs text-[#44474F]">Submissão aguardando análise</p>
                </div>
                <BadgeLike variant={pendingValidations > 0 ? 'warning' : 'success'}>{pendingValidations > 0 ? 'Pendente' : 'Aceito'}</BadgeLike>
              </div>
            ))}
          </div>
        </Card>

        <Card className="border border-[#E9E7EC] bg-white p-4">
          <SectionHeader title="Próximos exames" subtitle="Agendados nos próximos 30 dias" />
          <div className="space-y-2">
            {[...Array(Math.max(pendingExaminations, 1)).keys()].slice(0, 2).map((index) => (
              <div key={index} className="flex items-start gap-3 border-b border-[#F5F3F7] py-1.5 last:border-0">
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-[#D8E2FF]">
                  <Microscope size={14} className="text-[#315CAA]" />
                </div>
                <div className="flex-1">
                  <p className="text-sm font-medium text-[#1B1B1F]">Exame pendente</p>
                  <p className="text-xs text-[#44474F]">Qualificação ou defesa aguardando coordenação</p>
                </div>
                <BadgeLike variant={pendingExaminations > 0 ? 'warning' : 'success'}>{pendingExaminations > 0 ? 'Aguardando banca' : 'Confirmado'}</BadgeLike>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {reports.length > 0 && <div className="hidden" aria-hidden="true">{advisorCount}</div>}
    </div>
  )
}

function StatCard({
  label,
  value,
  sub,
  color,
  icon,
  to,
}: {
  label: string
  value: number
  sub: string
  color: string
  icon: ReactNode
  to: string
}) {
  return (
    <Link to={to}>
      <Card className="h-full border border-[#E9E7EC] bg-white p-4 transition hover:border-[#315CAA]">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-xs text-[#44474F]">{label}</p>
            <p className="text-2xl font-bold" style={{ color }}>{value}</p>
            <p className="mt-1 text-xs text-[#44474F]">{sub}</p>
          </div>
          <div className="flex h-8 w-8 items-center justify-center rounded-lg" style={{ backgroundColor: `${color}18`, color }}>
            {icon}
          </div>
        </div>
      </Card>
    </Link>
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

function ProgressLine({ label, value, max, color }: { label: string; value: number; max: number; color: string }) {
  const percent = Math.min(100, Math.round((value / max) * 100))
  return (
    <div>
      <div className="mb-1 flex justify-between text-xs">
        <span className="font-medium" style={{ color }}>{label}</span>
        <span className="text-[#44474F]">{value}/{max}</span>
      </div>
      <div className="flex items-center gap-2">
        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-[#E9E7EC]">
          <div className="h-full rounded-full" style={{ width: `${percent}%`, backgroundColor: color }} />
        </div>
        <span className="w-8 text-right text-xs text-[#44474F]">{percent}%</span>
      </div>
    </div>
  )
}

function BadgeLike({ variant, children }: { variant: 'warning' | 'success'; children: ReactNode }) {
  const styles = {
    warning: 'bg-[#FFDDB7] text-[#855400]',
    success: 'bg-[#D6FDE9] text-[#006D3F]',
  }
  return <span className={`inline-flex items-center rounded px-2 py-0.5 text-xs font-medium ${styles[variant]}`}>{children}</span>
}
