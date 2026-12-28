import { useEffect, useState } from 'react'
import { ChevronDown, ChevronRight, FileText } from 'lucide-react'

import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Card } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import {
  listPendingActivities,
  submitValidation,
  type PendingActivity,
  type ValidationDecision,
} from '@/services/validation'
import { proofFileUrl } from '@/services/productions'

const CONDITION_LABELS: Record<string, string> = {
  within_course_period: 'Dentro do período letivo',
  has_proof: 'Comprovante',
  type_active: 'Tipo de atividade ativo',
  within_category_limit: 'Dentro do limite da categoria',
}

const TYPE_LABELS: Record<string, string> = {
  publication: 'Publicação',
}

export default function ValidateActivities() {
  const [pendingActivities, setPendingActivities] = useState<PendingActivity[]>([])
  const [expandedActivityId, setExpandedActivityId] = useState<string | null>(null)
  const [rejectionTarget, setRejectionTarget] = useState<PendingActivity | null>(null)
  const [rejectionJustification, setRejectionJustification] = useState('')
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  useEffect(() => {
    listPendingActivities().then(setPendingActivities)
  }, [])

  async function decide(activityId: string, decision: ValidationDecision, justification = '') {
    setErrorMessage(null)
    try {
      await submitValidation(activityId, decision, justification)
      setPendingActivities((current) => current.filter((activity) => activity.activityId !== activityId))
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : 'Não foi possível registrar a decisão.')
    } finally {
      setRejectionTarget(null)
      setRejectionJustification('')
    }
  }

  return (
    <main className="w-full space-y-4">
      <header>
        <h1 className="text-base font-semibold text-[#1B1B1F]">Validações</h1>
        <p className="text-xs text-[#44474F]">Revise atividades pendentes e registre a decisão da coordenação.</p>
      </header>

      {errorMessage && (
        <Alert variant="destructive">
          <AlertDescription>{errorMessage}</AlertDescription>
        </Alert>
      )}

      <Card className="overflow-hidden border border-[#E9E7EC] bg-white">
        <Table>
          <TableHeader className="bg-[#FAF8FD]">
            <TableRow>
              <TableHead className="w-10" />
              <TableHead>Atividade</TableHead>
              <TableHead>Tipo</TableHead>
              <TableHead>Ano</TableHead>
              <TableHead>Elegibilidade</TableHead>
              <TableHead className="text-right">Ações</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {pendingActivities.length === 0 && (
              <TableRow>
                <TableCell colSpan={6} className="text-center text-body-medium text-muted-foreground">
                  Nenhuma atividade pendente de validação.
                </TableCell>
              </TableRow>
            )}
            {pendingActivities.map((activity) => (
              <ActivityRows
                key={activity.activityId}
                activity={activity}
                isExpanded={expandedActivityId === activity.activityId}
                onToggle={() =>
                  setExpandedActivityId((current) => (current === activity.activityId ? null : activity.activityId))
                }
                onAccept={() => decide(activity.activityId, 'accepted')}
                onAskRejection={() => setRejectionTarget(activity)}
              />
            ))}
          </TableBody>
        </Table>
      </Card>

      <Dialog
        open={rejectionTarget !== null}
        onOpenChange={(open) => {
          if (!open) {
            setRejectionTarget(null)
            setRejectionJustification('')
          }
        }}
      >
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Rejeitar atividade</DialogTitle>
            <DialogDescription>
              A atividade {rejectionTarget?.activityId} será rejeitada e não gerará créditos. Informe o motivo: ele
              fica registrado e é mostrado ao discente.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-2">
            <Label htmlFor="rejection-justification">Justificativa</Label>
            <Textarea
              id="rejection-justification"
              value={rejectionJustification}
              onChange={(event) => setRejectionJustification(event.target.value)}
              placeholder="Descreva por que a atividade está sendo rejeitada."
            />
          </div>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setRejectionTarget(null)}>
              Cancelar
            </Button>
            <Button
              variant="destructive"
              disabled={rejectionJustification.trim() === ''}
              onClick={() => rejectionTarget && decide(rejectionTarget.activityId, 'rejected', rejectionJustification)}
            >
              Rejeitar
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </main>
  )
}

interface ActivityRowsProps {
  activity: PendingActivity
  isExpanded: boolean
  onToggle: () => void
  onAccept: () => void
  onAskRejection: () => void
}

function ActivityRows({ activity, isExpanded, onToggle, onAccept, onAskRejection }: ActivityRowsProps) {
  return (
    <>
      <TableRow className="hover:bg-[#FAF8FD]">
        <TableCell>
          <Button variant="ghost" size="sm" onClick={onToggle} aria-label="Expandir detalhamento">
            {isExpanded ? <ChevronDown /> : <ChevronRight />}
          </Button>
        </TableCell>
        <TableCell>
          <div className="flex flex-col">
            <span className="text-body-medium text-foreground">{activity.title || 'Sem título'}</span>
            <span className="font-mono text-label-small uppercase tracking-[0.12em] text-muted-foreground">
              {activity.activityId}
            </span>
          </div>
        </TableCell>
        <TableCell>{TYPE_LABELS[activity.type] ?? activity.type}</TableCell>
        <TableCell className="tabular-nums">{activity.year}</TableCell>
        <TableCell>
          <Badge variant={activity.eligibility.verdict ? 'success' : 'warning'}>
            {activity.eligibility.verdict ? 'Elegível' : 'Inelegível'}
          </Badge>
        </TableCell>
        <TableCell className="text-right">
          <div className="flex justify-end gap-2">
            <Button variant="secondary" size="sm" onClick={onAskRejection}>
              Rejeitar
            </Button>
            <Button variant="outline" size="sm" onClick={onAccept}>
              Aceitar
            </Button>
          </div>
        </TableCell>
      </TableRow>
      {isExpanded && (
        <TableRow>
          <TableCell colSpan={6}>
            <div className="space-y-4 p-4">
              {activity.observation && (
                <p className="text-body-medium">
                  <span className="text-muted-foreground">Observação: </span>
                  {activity.observation}
                </p>
              )}
              {activity.hasProof ? (
                <a
                  href={proofFileUrl(activity.activityId)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-2 text-body-medium text-primary underline"
                >
                  <FileText size={18} />
                  Abrir comprovante
                </a>
              ) : (
                <p className="text-body-medium text-muted-foreground">Sem comprovante anexado.</p>
              )}
              <ul className="space-y-2">
                {Object.entries(activity.eligibility.conditions).map(([condition, holds]) => (
                  <li key={condition} className="flex items-center gap-2">
                    <Badge variant={holds ? 'success' : 'neutral'}>{holds ? 'Cumprido' : 'Pendente'}</Badge>
                    <span className="text-body-medium">{CONDITION_LABELS[condition] ?? condition}</span>
                  </li>
                ))}
              </ul>
            </div>
          </TableCell>
        </TableRow>
      )}
    </>
  )
}
