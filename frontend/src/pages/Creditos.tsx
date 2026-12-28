import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { AlertTriangle } from 'lucide-react'
import { getCredits, type CreditSummary } from '@/services/credits'

interface CreditosProps {
  enrollment?: string
}

export default function Creditos({ enrollment = '2026000001' }: CreditosProps) {
  const [summary, setSummary] = useState<CreditSummary | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    getCredits(enrollment)
      .then((data) => { if (active) setSummary(data) })
      .catch((err: Error) => { if (active) setError(err.message) })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [enrollment])

  const fulfilled = (ok: boolean) =>
    ok ? <Badge variant="success">Cumprido</Badge> : <Badge variant="neutral">Pendente</Badge>
  const progress = (value: number, max: number) => {
    if (max <= 0) {
      return 0
    }
    return Math.min(100, Math.round((value / max) * 100))
  }

  if (loading) {
    return (
      <div className="w-full p-6 space-y-4">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-32 w-full" />
        <Skeleton className="h-32 w-full" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="w-full p-6">
        <Alert variant="destructive">
          <AlertTriangle className="size-4" />
          <AlertTitle>Erro</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      </div>
    )
  }

  const total = summary?.total ?? 0
  const fromCourses = summary?.from_courses ?? 0
  const byGroup = summary?.by_group ?? {}
  const policy = summary?.policy ?? { min_total: 0, min_from_courses: 0, min_per_group: {} }

  const groupsOk = Object.entries(policy.min_per_group).every(
    ([group, min]) => (byGroup[group] ?? 0) >= min,
  )

  return (
    <div className="w-full space-y-5">
      <header>
        <h1 className="text-base font-semibold text-[#1B1B1F]">Créditos</h1>
        <p className="text-xs text-[#44474F]">Resumo de integralização da matrícula {enrollment}.</p>
      </header>

      <div className="grid grid-cols-2 gap-3">
        <Card className="border border-[#E9E7EC] bg-white p-4">
          <p className="text-xs text-[#44474F]">Total acumulado</p>
          <p className="text-2xl font-bold text-[#315CAA]">{total}/{policy.min_total}</p>
          <p className="mt-1 text-xs text-[#44474F]">Créditos mínimos totais</p>
        </Card>
        <Card className="border border-[#E9E7EC] bg-white p-4">
          <p className="text-xs text-[#44474F]">Em disciplinas</p>
          <p className="text-2xl font-bold text-[#006D3F]">{fromCourses}/{policy.min_from_courses}</p>
          <p className="mt-1 text-xs text-[#44474F]">Mínimo em componentes</p>
        </Card>
      </div>

      <Card className="border border-[#E9E7EC] bg-white">
        <CardHeader className="p-4">
          <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Totais</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 p-4 pt-0">
          <CreditProgress label={`Total acumulado (mín. ${policy.min_total})`} value={total} max={policy.min_total} percent={progress(total, policy.min_total)} ok={total >= policy.min_total} fulfilled={fulfilled} />
          <CreditProgress label={`De disciplinas (mín. ${policy.min_from_courses})`} value={fromCourses} max={policy.min_from_courses} percent={progress(fromCourses, policy.min_from_courses)} ok={fromCourses >= policy.min_from_courses} fulfilled={fulfilled} />
        </CardContent>
      </Card>

      <Card className="border border-[#E9E7EC] bg-white">
        <CardHeader className="p-4">
          <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Por grupo curricular</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 p-4 pt-0">
          {Object.entries(policy.min_per_group).map(([group, min]) => {
            const amount = byGroup[group] ?? 0
            return (
              <CreditProgress key={group} label={`Grupo ${group} (mín. ${min})`} value={amount} max={min} percent={progress(amount, min)} ok={amount >= min} fulfilled={fulfilled} />
            )
          })}
          <div className="flex items-center justify-between border-t border-border pt-4">
            <span className="text-label-medium text-muted-foreground">Mínimos por grupo</span>
            {fulfilled(groupsOk)}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

function CreditProgress({
  label,
  value,
  max,
  percent,
  ok,
  fulfilled,
}: {
  label: string
  value: number
  max: number
  percent: number
  ok: boolean
  fulfilled: (ok: boolean) => ReactNode
}) {
  return (
    <div>
      <div className="mb-1 flex items-center justify-between gap-3">
        <span className="text-sm text-[#44474F]">{label}</span>
        <div className="flex items-center gap-2">
          <span className="font-mono text-xs text-[#1B1B1F]">{value}/{max}</span>
          {fulfilled(ok)}
        </div>
      </div>
      <div className="h-1.5 overflow-hidden rounded-full bg-[#E9E7EC]">
        <div className="h-full rounded-full bg-[#315CAA]" style={{ width: `${percent}%` }} />
      </div>
    </div>
  )
}
