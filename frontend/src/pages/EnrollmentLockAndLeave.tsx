import { useEffect, useState } from 'react'

import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import {
  decideEnrollmentLock,
  listPendingEnrollmentLocks,
  listStudentEnrollmentLocks,
  requestEnrollmentLock,
  type EnrollmentLock,
  type EnrollmentLockDecision,
  type EnrollmentLockStatus,
} from '@/services/enrollmentLocks'
import {
  decideLeave,
  listPendingLeaves,
  listStudentLeaves,
  requestLeave,
  type Leave,
  type LeaveDecision,
  type LeaveStatus,
} from '@/services/leaves'

type EnrollmentLockAndLeaveProps = {
  profile: 'student' | 'advisor' | 'coordinator'
  enrollment: string
}

type DecisionTarget =
  | { type: 'lock'; item: EnrollmentLock; decision: EnrollmentLockDecision }
  | { type: 'leave'; item: Leave; decision: LeaveDecision }

const STATUS_LABELS: Record<EnrollmentLockStatus | LeaveStatus, string> = {
  pending_coordination_decision: 'Aguardando decisão da coordenação',
  granted: 'Concedida',
  rejected: 'Rejeitada',
}

export default function EnrollmentLockAndLeave({ profile, enrollment }: EnrollmentLockAndLeaveProps) {
  const [locks, setLocks] = useState<EnrollmentLock[]>([])
  const [leaves, setLeaves] = useState<Leave[]>([])
  const [lockForm, setLockForm] = useState({ justification: '', startDate: '', endDate: '' })
  const [leaveForm, setLeaveForm] = useState({ justification: '', startDate: '', endDate: '' })
  const [decisionReason, setDecisionReason] = useState('')
  const [countsAgainstDeadline, setCountsAgainstDeadline] = useState(true)
  const [decisionTarget, setDecisionTarget] = useState<DecisionTarget | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  async function loadRequests() {
    try {
      const nextLocks = profile === 'coordinator'
        ? await listPendingEnrollmentLocks()
        : await listStudentEnrollmentLocks(enrollment)
      const nextLeaves = profile === 'coordinator' ? await listPendingLeaves() : await listStudentLeaves(enrollment)
      setLocks(nextLocks)
      setLeaves(nextLeaves)
      setError(null)
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível carregar as solicitações.')
    }
  }

  useEffect(() => {
    const lockRequest = profile === 'coordinator'
      ? listPendingEnrollmentLocks()
      : listStudentEnrollmentLocks(enrollment)
    const leaveRequest = profile === 'coordinator' ? listPendingLeaves() : listStudentLeaves(enrollment)

    Promise.all([lockRequest, leaveRequest])
      .then(([nextLocks, nextLeaves]) => {
        setLocks(nextLocks)
        setLeaves(nextLeaves)
        setError(null)
      })
      .catch((caught: unknown) => {
        setError(caught instanceof Error ? caught.message : 'Não foi possível carregar as solicitações.')
      })
  }, [enrollment, profile])

  async function submitEnrollmentLock(event: React.FormEvent) {
    event.preventDefault()
    setIsSubmitting(true)
    setError(null)
    try {
      await requestEnrollmentLock(enrollment, lockForm.justification, lockForm.startDate, lockForm.endDate)
      setLockForm({ justification: '', startDate: '', endDate: '' })
      await loadRequests()
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível solicitar o trancamento.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function submitLeave(event: React.FormEvent) {
    event.preventDefault()
    setIsSubmitting(true)
    setError(null)
    try {
      await requestLeave(enrollment, leaveForm.justification, leaveForm.startDate, leaveForm.endDate)
      setLeaveForm({ justification: '', startDate: '', endDate: '' })
      await loadRequests()
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível solicitar a licença.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function submitDecision() {
    if (!decisionTarget) return
    setIsSubmitting(true)
    setError(null)
    try {
      if (decisionTarget.type === 'lock') {
        await decideEnrollmentLock(decisionTarget.item.enrollment_lock_id, decisionTarget.decision, decisionReason)
      } else {
        await decideLeave(
          decisionTarget.item.leave_id,
          decisionTarget.decision,
          countsAgainstDeadline,
          decisionReason,
        )
      }
      closeDecision()
      await loadRequests()
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível registrar a decisão.')
    } finally {
      setIsSubmitting(false)
    }
  }

  function openDecision(target: DecisionTarget) {
    setDecisionTarget(target)
    setDecisionReason('')
    setCountsAgainstDeadline(true)
  }

  function closeDecision() {
    setDecisionTarget(null)
    setDecisionReason('')
    setCountsAgainstDeadline(true)
  }

  const isStudent = profile === 'student'

  return (
    <main className="w-full space-y-6 p-6">
      <header className="space-y-2">
        <h1 className="font-heading text-headline-medium">Trancamento e licença</h1>
        <p className="text-body-medium text-muted-foreground">
          Solicite e acompanhe trancamentos de matrícula e licenças autorizadas.
        </p>
      </header>

      {error && <Alert variant="destructive"><AlertDescription>{error}</AlertDescription></Alert>}

      {isStudent && (
        <div className="grid gap-4 lg:grid-cols-2">
          <RequestForm
            title="Solicitar trancamento"
            description="Informe a justificativa e o período solicitado."
            form={lockForm}
            justificationPlaceholder="Ex: solicito trancamento por motivo de saúde, com retorno previsto no próximo semestre."
            submitLabel="Solicitar trancamento"
            isSubmitting={isSubmitting}
            onChange={setLockForm}
            onSubmit={submitEnrollmentLock}
          />
          <RequestForm
            title="Solicitar licença"
            description="Informe a justificativa e o período da licença."
            form={leaveForm}
            justificationPlaceholder="Ex: licença maternidade no período informado, com documentação anexada no processo."
            submitLabel="Solicitar licença"
            isSubmitting={isSubmitting}
            onChange={setLeaveForm}
            onSubmit={submitLeave}
          />
        </div>
      )}

      <section className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Trancamento</CardTitle>
            <CardDescription>{profile === 'coordinator' ? 'Pendentes da coordenação' : 'Suas solicitações'}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {locks.length === 0 && <p className="text-body-medium text-muted-foreground">Nenhum trancamento encontrado.</p>}
            {locks.map((lock) => (
              <RequestCard key={lock.enrollment_lock_id} item={lock}>
                {profile === 'coordinator' && (
                  <DecisionButtons
                    onGrant={() => openDecision({ type: 'lock', item: lock, decision: 'granted' })}
                    onReject={() => openDecision({ type: 'lock', item: lock, decision: 'rejected' })}
                  />
                )}
              </RequestCard>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Licença</CardTitle>
            <CardDescription>{profile === 'coordinator' ? 'Pendentes da coordenação' : 'Suas solicitações'}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {leaves.length === 0 && <p className="text-body-medium text-muted-foreground">Nenhuma licença encontrada.</p>}
            {leaves.map((leave) => (
              <RequestCard key={leave.leave_id} item={leave}>
                <p className="text-body-small text-muted-foreground">
                  Dias descontáveis: {leave.discountable_days}
                </p>
                {profile === 'coordinator' && (
                  <DecisionButtons
                    onGrant={() => openDecision({ type: 'leave', item: leave, decision: 'granted' })}
                    onReject={() => openDecision({ type: 'leave', item: leave, decision: 'rejected' })}
                  />
                )}
              </RequestCard>
            ))}
          </CardContent>
        </Card>
      </section>

      <Dialog open={decisionTarget !== null} onOpenChange={(open) => !open && closeDecision()}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{decisionTarget?.decision === 'granted' ? 'Conceder solicitação' : 'Rejeitar solicitação'}</DialogTitle>
          </DialogHeader>
          {decisionTarget?.type === 'leave' && decisionTarget.decision === 'granted' && (
            <label className="flex items-center gap-2 text-body-medium">
              <Checkbox checked={countsAgainstDeadline} onCheckedChange={(checked) => setCountsAgainstDeadline(checked === true)} />
              Conta no prazo de integralização
            </label>
          )}
          <Field
            label="Motivo da decisão"
            value={decisionReason}
            onChange={setDecisionReason}
            placeholder="Ex: solicitação deferida conforme documentação apresentada."
          />
          <DialogFooter>
            <Button variant="ghost" onClick={closeDecision}>Cancelar</Button>
            <Button disabled={isSubmitting || !decisionReason.trim()} onClick={() => void submitDecision()}>
              Confirmar decisão
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </main>
  )
}

function RequestForm({
  title,
  description,
  form,
  justificationPlaceholder,
  submitLabel,
  isSubmitting,
  onChange,
  onSubmit,
}: {
  title: string
  description: string
  form: { justification: string; startDate: string; endDate: string }
  justificationPlaceholder: string
  submitLabel: string
  isSubmitting: boolean
  onChange: (form: { justification: string; startDate: string; endDate: string }) => void
  onSubmit: (event: React.FormEvent) => void
}) {
  const isDisabled = isSubmitting || !form.justification.trim() || !form.startDate || !form.endDate
  return (
    <Card>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
        <CardDescription>{description}</CardDescription>
      </CardHeader>
      <CardContent>
        <form className="space-y-4" onSubmit={onSubmit}>
          <Field
            label="Justificativa"
            value={form.justification}
            onChange={(value) => onChange({ ...form, justification: value })}
            placeholder={justificationPlaceholder}
          />
          <DateField label="Data inicial" value={form.startDate} onChange={(value) => onChange({ ...form, startDate: value })} />
          <DateField label="Data final" value={form.endDate} onChange={(value) => onChange({ ...form, endDate: value })} />
          <Button type="submit" disabled={isDisabled}>{submitLabel}</Button>
        </form>
      </CardContent>
    </Card>
  )
}

function RequestCard({
  item,
  children,
}: {
  item: EnrollmentLock | Leave
  children: React.ReactNode
}) {
  return (
    <Card className="p-4">
      <div className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <p className="text-title-small">Matrícula {item.enrollment}</p>
          <Badge variant={item.status === 'granted' ? 'success' : item.status === 'rejected' ? 'destructive' : 'warning'}>
            {STATUS_LABELS[item.status]}
          </Badge>
        </div>
        <div className="space-y-1 text-body-medium">
          <p><strong>Período:</strong> {formatDate(item.start_date)} a {formatDate(item.end_date)}</p>
          <p><strong>Justificativa:</strong> {item.justification}</p>
          {item.decision_reason && <p><strong>Motivo da decisão:</strong> {item.decision_reason}</p>}
        </div>
        {children}
      </div>
    </Card>
  )
}

function DecisionButtons({ onGrant, onReject }: { onGrant: () => void; onReject: () => void }) {
  return (
    <div className="flex gap-2">
      <Button variant="outline" onClick={onGrant}>Conceder</Button>
      <Button variant="destructive" onClick={onReject}>Rejeitar</Button>
    </div>
  )
}

function Field({
  label,
  value,
  onChange,
  placeholder,
}: {
  label: string
  value: string
  onChange: (value: string) => void
  placeholder?: string
}) {
  const id = label.toLowerCase().replaceAll(' ', '-')
  return (
    <div className="space-y-2">
      <Label htmlFor={id}>{label}</Label>
      <Textarea id={id} value={value} onChange={(event) => onChange(event.target.value)} placeholder={placeholder} />
    </div>
  )
}

function DateField({ label, value, onChange }: { label: string; value: string; onChange: (value: string) => void }) {
  const id = label.toLowerCase().replaceAll(' ', '-')
  return (
    <div className="space-y-2">
      <Label htmlFor={id}>{label}</Label>
      <Input id={id} type="date" value={value} onChange={(event) => onChange(event.target.value)} />
    </div>
  )
}

function formatDate(value: string) {
  return new Date(`${value}T00:00:00`).toLocaleDateString('pt-BR')
}
