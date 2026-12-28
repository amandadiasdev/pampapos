import { useEffect, useState } from 'react'
import { CheckCircle2, XCircle } from 'lucide-react'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import {
  confirmSchedule,
  createExaminationSchedule,
  fetchExaminationSchedules,
  rejectSchedule,
} from './examinationService'
import type { ExaminationKind, ExaminationSchedule, ReviewStatus } from './examinationTypes'

interface Props {
  enrollment: string
  kind: ExaminationKind
  role: 'advisor' | 'coordinator' | 'student'
}

const kindLabel: Record<ExaminationKind, string> = {
  qualification: 'Qualificação',
  defense: 'Defesa',
}

const statusLabel: Record<ReviewStatus, string> = {
  draft: 'Rascunho',
  confirmed: 'Confirmado',
  rejected: 'Devolvido',
}

const statusVariant: Record<ReviewStatus, string> = {
  draft: 'bg-secondary text-secondary-foreground',
  confirmed: 'bg-success-bg text-success-foreground',
  rejected: 'bg-destructive/10 text-destructive',
}

export default function ExaminationSchedulePage({ enrollment, kind, role }: Props) {
  const [schedules, setSchedules] = useState<ExaminationSchedule[]>([])
  const [scheduledAt, setScheduledAt] = useState('')
  const [location, setLocation] = useState('')
  const [title, setTitle] = useState('')
  const [rejectReason, setRejectReason] = useState('')
  const [rejectingId, setRejectingId] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  function clearMessages() {
    setSuccess(null)
    setError(null)
  }

  useEffect(() => {
    let active = true
    fetchExaminationSchedules(kind)
      .then((all) => {
        if (active) setSchedules(all.filter((schedule) => schedule.enrollment === enrollment))
      })
      .catch(() => undefined)
    return () => {
      active = false
    }
  }, [enrollment, kind])

  async function load() {
    const all = await fetchExaminationSchedules(kind)
    setSchedules(all.filter((schedule) => schedule.enrollment === enrollment))
  }

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault()
    clearMessages()
    try {
      await createExaminationSchedule(enrollment, kind, { scheduled_at: scheduledAt, location, title })
      setSuccess('Agendamento criado como rascunho. Aguardando confirmação da Coordenação.')
      setScheduledAt('')
      setLocation('')
      setTitle('')
      void load()
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  async function handleConfirm(scheduleId: string) {
    clearMessages()
    try {
      await confirmSchedule(scheduleId, kind)
      setSuccess('Agendamento confirmado.')
      void load()
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  async function handleReject(scheduleId: string) {
    clearMessages()
    if (!rejectReason.trim()) {
      setError('Informe o motivo da devolução.')
      return
    }
    try {
      await rejectSchedule(scheduleId, kind, rejectReason)
      setSuccess('Agendamento devolvido para correção.')
      setRejectingId(null)
      setRejectReason('')
      void load()
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  return (
    <div className="space-y-4">
      {error && (
        <Alert variant="destructive">
          <XCircle size={16} />
          <AlertTitle>Atenção</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
      {success && (
        <Alert className="bg-success-bg text-success-foreground">
          <CheckCircle2 size={16} />
          <AlertTitle>Sucesso</AlertTitle>
          <AlertDescription>{success}</AlertDescription>
        </Alert>
      )}

      {role === 'advisor' && (
        <Card className="border border-[#E9E7EC] bg-white">
          <CardHeader className="p-4">
            <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Novo agendamento de {kindLabel[kind].toLowerCase()}</CardTitle>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <form onSubmit={handleCreate} className="space-y-4">
              <div className="space-y-1">
                <label className="text-label-medium">Título do trabalho</label>
                <input
                  className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Título da dissertação ou proposta"
                  required
                />
              </div>
              <div className="space-y-1">
                <label className="text-label-medium">Data e horário</label>
                <input
                  type="datetime-local"
                  className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                  value={scheduledAt}
                  onChange={(e) => setScheduledAt(e.target.value)}
                  required
                />
              </div>
              <div className="space-y-1">
                <label className="text-label-medium">Local ou link</label>
                <input
                  className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  placeholder="Ex: Sala 101 ou https://meet.example.com/xyz"
                  required
                />
              </div>
              <Button type="submit" disabled={!title || !scheduledAt || !location}>
                Criar rascunho
              </Button>
            </form>
          </CardContent>
        </Card>
      )}

      <div className="space-y-4">
        <p className="text-sm font-semibold text-[#1B1B1F]">Agendamentos</p>
        {schedules.length === 0 && (
          <p className="text-body-medium text-muted-foreground">Nenhum agendamento registrado.</p>
        )}
        {schedules.map((s) => (
          <Card key={s.examination_schedule_id} className="border border-[#E9E7EC] bg-white">
            <CardContent className="space-y-2 p-4">
              <div className="flex items-start justify-between gap-4">
                <div className="space-y-1">
                  <p className="text-sm font-medium text-[#1B1B1F]">{s.title}</p>
                  <p className="text-xs text-[#44474F]">
                    {new Date(s.scheduled_at).toLocaleString('pt-BR')} · {s.location}
                  </p>
                </div>
                <Badge className={statusVariant[s.review_status]}>{statusLabel[s.review_status]}</Badge>
              </div>

              {s.review_status === 'rejected' && s.rejection_reason && (
                <p className="text-body-small text-destructive">Motivo: {s.rejection_reason}</p>
              )}

              {role === 'coordinator' && s.review_status === 'draft' && (
                <div className="flex gap-2 pt-2">
                  <Button size="sm" onClick={() => handleConfirm(s.examination_schedule_id)}>
                    Confirmar
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => setRejectingId(s.examination_schedule_id)}
                  >
                    Devolver
                  </Button>
                </div>
              )}

              {rejectingId === s.examination_schedule_id && (
                <div className="space-y-2 pt-2">
                  <input
                    className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                    placeholder="Motivo da devolução"
                    value={rejectReason}
                    onChange={(e) => setRejectReason(e.target.value)}
                  />
                  <div className="flex gap-2">
                    <Button size="sm" variant="destructive" onClick={() => handleReject(s.examination_schedule_id)}>
                      Confirmar devolução
                    </Button>
                    <Button size="sm" variant="ghost" onClick={() => setRejectingId(null)}>
                      Cancelar
                    </Button>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  )
}
