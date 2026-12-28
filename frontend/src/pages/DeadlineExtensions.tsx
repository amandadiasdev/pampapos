import { useCallback, useEffect, useState } from 'react'

import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import {
  addAdvisorOpinion,
  decideDeadlineExtension,
  listPendingDeadlineExtensions,
  listStudentDeadlineExtensions,
  requestDeadlineExtension,
  type DeadlineExtension,
  type DeadlineExtensionDecision,
  type DeadlineExtensionStatus,
} from '@/services/deadlineExtensions'

type DeadlineExtensionsProps = {
  profile: 'student' | 'advisor' | 'coordinator'
  enrollment: string
  showAllForAdvisor?: boolean
}

const STATUS_LABELS: Record<DeadlineExtensionStatus, string> = {
  pending_advisor_opinion: 'Aguardando parecer do orientador',
  pending_coordination_decision: 'Aguardando decisão da coordenação',
  granted: 'Em prorrogação',
  rejected: 'Rejeitada',
}

export default function DeadlineExtensions({ profile, enrollment, showAllForAdvisor = false }: DeadlineExtensionsProps) {
  const [extensions, setExtensions] = useState<DeadlineExtension[]>([])
  const [justification, setJustification] = useState('')
  const [updatedStudyPlan, setUpdatedStudyPlan] = useState('')
  const [opinion, setOpinion] = useState('')
  const [decisionReason, setDecisionReason] = useState('')
  const [decisionTarget, setDecisionTarget] = useState<DeadlineExtension | null>(null)
  const [decision, setDecision] = useState<DeadlineExtensionDecision>('granted')
  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  const loadExtensions = useCallback(async () => {
    try {
      const loaded = profile === 'coordinator'
        ? await listPendingDeadlineExtensions()
        : await listStudentDeadlineExtensions(enrollment)
      setError(null)
      setExtensions(loaded)
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível carregar as solicitações.')
    }
  }, [enrollment, profile])

  useEffect(() => {
    const request = profile === 'coordinator'
      ? listPendingDeadlineExtensions()
      : listStudentDeadlineExtensions(enrollment)

    request
      .then((loaded) => {
        setError(null)
        setExtensions(loaded)
      })
      .catch((caught: unknown) => {
        setError(caught instanceof Error ? caught.message : 'Não foi possível carregar as solicitações.')
      })
  }, [enrollment, profile])

  async function submitRequest(event: React.FormEvent) {
    event.preventDefault()
    setIsSubmitting(true)
    setError(null)
    try {
      await requestDeadlineExtension(enrollment, justification, updatedStudyPlan)
      setJustification('')
      setUpdatedStudyPlan('')
      await loadExtensions()
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível solicitar a prorrogação.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function submitOpinion(deadlineExtensionId: string) {
    setIsSubmitting(true)
    setError(null)
    try {
      await addAdvisorOpinion(deadlineExtensionId, opinion)
      setOpinion('')
      await loadExtensions()
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível registrar o parecer.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function submitDecision() {
    if (!decisionTarget) return
    setIsSubmitting(true)
    setError(null)
    try {
      await decideDeadlineExtension(decisionTarget.deadline_extension_id, decision, decisionReason)
      setDecisionTarget(null)
      setDecisionReason('')
      await loadExtensions()
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível registrar a decisão.')
    } finally {
      setIsSubmitting(false)
    }
  }

  const visibleExtensions = profile === 'advisor' && !showAllForAdvisor
    ? extensions.filter((extension) => extension.status === 'pending_advisor_opinion')
    : extensions

  function openDecision(extension: DeadlineExtension, nextDecision: DeadlineExtensionDecision) {
    setDecisionTarget(extension)
    setDecision(nextDecision)
    setDecisionReason('')
  }

  return (
    <main className="w-full space-y-4">
      <header>
        <h1 className="text-base font-semibold text-[#1B1B1F]">Prorrogações</h1>
        <p className="text-xs text-[#44474F]">Solicite e acompanhe a análise da prorrogação do prazo máximo de integralização.</p>
      </header>

      {error && <Alert variant="destructive"><AlertDescription>{error}</AlertDescription></Alert>}

      {profile === 'student' && (
        <Card className="border border-[#E9E7EC] bg-white">
          <CardHeader className="p-4">
            <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Solicitar prorrogação</CardTitle>
            <CardDescription className="text-xs text-[#44474F]">Informe a justificativa e o plano de estudo atualizado.</CardDescription>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <form className="space-y-4" onSubmit={submitRequest}>
              <Field
                label="Justificativa"
                value={justification}
                onChange={setJustification}
                placeholder="Ex: precisei repetir a coleta de dados após mudança no protocolo experimental."
              />
              <Field
                label="Plano de estudo atualizado"
                value={updatedStudyPlan}
                onChange={setUpdatedStudyPlan}
                placeholder="Ex: 2026/2: concluir experimentos. 2027/1: qualificação. 2027/2: defesa."
              />
              <Button type="submit" disabled={isSubmitting || !justification.trim() || !updatedStudyPlan.trim()}>
                Solicitar prorrogação
              </Button>
            </form>
          </CardContent>
        </Card>
      )}

      <section className="space-y-4">
        {visibleExtensions.length === 0 && <Card className="border border-[#E9E7EC] bg-white p-4 text-muted-foreground">Nenhuma solicitação encontrada.</Card>}
        {visibleExtensions.map((extension) => (
          <Card key={extension.deadline_extension_id} className="border border-[#E9E7EC] bg-white">
            <CardHeader className="p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Matrícula {extension.enrollment}</CardTitle>
                <Badge variant={extension.status === 'granted' ? 'success' : extension.status === 'rejected' ? 'destructive' : 'warning'}>
                  {STATUS_LABELS[extension.status]}
                </Badge>
              </div>
              <CardDescription className="text-xs text-[#44474F]">Solicitação de {new Date(extension.created_at).toLocaleDateString('pt-BR')}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4 p-4 pt-0">
              <RequestDetails extension={extension} />
              {profile === 'advisor' && (
                <div className="space-y-3">
                  <Field
                    label="Parecer do orientador"
                    value={opinion}
                    onChange={setOpinion}
                    placeholder="Ex: sou favorável à prorrogação porque o novo cronograma é viável."
                  />
                  <Button disabled={isSubmitting || !opinion.trim()} onClick={() => void submitOpinion(extension.deadline_extension_id)}>
                    Registrar parecer
                  </Button>
                </div>
              )}
              {profile === 'coordinator' && (
                <div className="flex gap-2">
                  <Button variant="outline" onClick={() => openDecision(extension, 'granted')}>Conceder</Button>
                  <Button variant="destructive" onClick={() => openDecision(extension, 'rejected')}>Rejeitar</Button>
                </div>
              )}
            </CardContent>
          </Card>
        ))}
      </section>

      <Dialog open={decisionTarget !== null} onOpenChange={(open) => !open && setDecisionTarget(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{decision === 'granted' ? 'Conceder prorrogação' : 'Rejeitar prorrogação'}</DialogTitle>
            <DialogDescription>Registre o motivo da decisão da coordenação.</DialogDescription>
          </DialogHeader>
          <Field
            label="Motivo da decisão"
            value={decisionReason}
            onChange={setDecisionReason}
            placeholder="Ex: solicitação concedida por um semestre, conforme justificativa e parecer do orientador."
          />
          <DialogFooter>
            <Button variant="ghost" onClick={() => setDecisionTarget(null)}>Cancelar</Button>
            <Button disabled={isSubmitting || !decisionReason.trim()} onClick={() => void submitDecision()}>
              Confirmar decisão
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </main>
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

function RequestDetails({ extension }: { extension: DeadlineExtension }) {
  return (
    <div className="space-y-2 text-body-medium">
      <p><strong>Justificativa:</strong> {extension.justification}</p>
      <p><strong>Plano de estudo atualizado:</strong> {extension.updated_study_plan}</p>
      {extension.advisor_opinion && <p><strong>Parecer do orientador:</strong> {extension.advisor_opinion}</p>}
      {extension.decision_reason && <p><strong>Motivo da decisão:</strong> {extension.decision_reason}</p>}
    </div>
  )
}
