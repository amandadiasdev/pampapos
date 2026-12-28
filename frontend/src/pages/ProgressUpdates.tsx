import { useEffect, useState } from 'react'
import { Edit2, Trash2 } from 'lucide-react'

import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Textarea } from '@/components/ui/textarea'
import {
  deleteProgressUpdate,
  listUpdatesForTask,
  reviewProgressUpdate,
  submitProgressUpdate,
  updateProgressUpdate,
  type ProgressUpdate,
} from '@/services/progressUpdates'

type ProgressUpdatesProps = {
  taskId: string
  studentId: string
  userRole: 'student' | 'advisor'
}

const STATUS_LABELS: Record<ProgressUpdate['review_status'], string> = {
  pending_review: 'Pendente de revisão',
  reviewed: 'Revisada',
  changes_requested: 'Ajustes solicitados',
}

export default function ProgressUpdates({ taskId, studentId, userRole }: ProgressUpdatesProps) {
  const [updates, setUpdates] = useState<ProgressUpdate[]>([])
  const [newText, setNewText] = useState('')
  const [editingUpdateId, setEditingUpdateId] = useState<string | null>(null)
  const [editingText, setEditingText] = useState('')
  const [advisorNote, setAdvisorNote] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [refreshCount, setRefreshCount] = useState(0)

  useEffect(() => {
    let active = true

    async function fetchUpdates() {
      try {
        const data = await listUpdatesForTask(taskId)
        if (active) {
          setUpdates(data)
          setError(null)
        }
      } catch {
        if (active) {
          setError('Erro ao carregar atualizações.')
        }
      }
    }

    void fetchUpdates()
    return () => {
      active = false
    }
  }, [taskId, refreshCount])

  async function handleSubmit() {
    if (!newText.trim()) {
      return
    }
    try {
      await submitProgressUpdate(taskId, studentId, newText)
      setNewText('')
      setRefreshCount((current) => current + 1)
    } catch {
      setError('Erro ao salvar atualização.')
    }
  }

  async function handleReview(updateId: string, status: 'reviewed' | 'changes_requested') {
    try {
      await reviewProgressUpdate(updateId, status, advisorNote)
      setAdvisorNote('')
      setRefreshCount((current) => current + 1)
    } catch {
      setError('Erro ao registrar revisão.')
    }
  }

  async function handleUpdate(updateId: string) {
    if (!editingText.trim()) {
      return
    }
    try {
      await updateProgressUpdate(updateId, editingText)
      setEditingUpdateId(null)
      setEditingText('')
      setRefreshCount((current) => current + 1)
    } catch {
      setError('Erro ao editar atualização.')
    }
  }

  async function handleDelete(updateId: string) {
    try {
      await deleteProgressUpdate(updateId)
      setRefreshCount((current) => current + 1)
    } catch {
      setError('Erro ao excluir atualização.')
    }
  }

  return (
    <div className="space-y-3 rounded-md bg-surface-container-lowest p-3 text-left">
      {error && <Alert variant="destructive"><AlertDescription>{error}</AlertDescription></Alert>}

      {userRole === 'student' && (
        <div className="space-y-2">
          <Textarea
            placeholder="Ex: concluí a revisão da introdução e anexei a nova versão."
            value={newText}
            onChange={(event) => setNewText(event.target.value)}
          />
          <Button type="button" size="sm" onClick={() => void handleSubmit()} disabled={!newText.trim()}>
            Enviar atualização
          </Button>
        </div>
      )}

      {updates.length === 0 ? (
        <p className="text-body-small text-muted-foreground">Nenhuma atualização registrada.</p>
      ) : (
        <div className="space-y-2">
          {updates.map((update) => (
            <Card key={update.progress_update_id} className="space-y-3 p-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-body-small text-muted-foreground">
                  Enviado em {new Date(update.submitted_at).toLocaleDateString('pt-BR')}
                </p>
                <div className="flex items-center gap-1">
                  <Badge variant={badgeVariant(update.review_status)}>{STATUS_LABELS[update.review_status]}</Badge>
                  {userRole === 'student' && update.student_id === studentId && (
                    <>
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon-sm"
                        aria-label="Editar atualização"
                        onClick={() => {
                          setEditingUpdateId(update.progress_update_id)
                          setEditingText(update.text)
                        }}
                      >
                        <Edit2 className="size-4" />
                      </Button>
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon-sm"
                        aria-label="Excluir atualização"
                        onClick={() => void handleDelete(update.progress_update_id)}
                      >
                        <Trash2 className="size-4" />
                      </Button>
                    </>
                  )}
                </div>
              </div>
              {editingUpdateId === update.progress_update_id ? (
                <div className="space-y-2">
                  <Textarea value={editingText} onChange={(event) => setEditingText(event.target.value)} />
                  <div className="flex flex-wrap gap-2">
                    <Button type="button" size="sm" onClick={() => void handleUpdate(update.progress_update_id)} disabled={!editingText.trim()}>
                      Salvar
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      variant="ghost"
                      onClick={() => {
                        setEditingUpdateId(null)
                        setEditingText('')
                      }}
                    >
                      Cancelar
                    </Button>
                  </div>
                </div>
              ) : (
                <p className="text-body-medium">{update.text}</p>
              )}

              {userRole === 'advisor' && update.review_status === 'pending_review' && (
                <div className="space-y-2 border-t border-border pt-3">
                  <Textarea
                    placeholder="Ex: detalhar melhor a metodologia antes da próxima reunião."
                    value={advisorNote}
                    onChange={(event) => setAdvisorNote(event.target.value)}
                  />
                  <div className="flex flex-wrap gap-2">
                    <Button type="button" size="sm" onClick={() => void handleReview(update.progress_update_id, 'reviewed')}>
                      Marcar como revisada
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={() => void handleReview(update.progress_update_id, 'changes_requested')}
                    >
                      Solicitar ajustes
                    </Button>
                  </div>
                </div>
              )}

              {update.advisor_note && (
                <div className="rounded-md bg-secondary-container/50 p-2 text-body-small">
                  <strong>Nota do orientador:</strong> {update.advisor_note}
                </div>
              )}
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}

function badgeVariant(status: ProgressUpdate['review_status']): 'warning' | 'success' | 'destructive' {
  if (status === 'reviewed') {
    return 'success'
  }
  if (status === 'changes_requested') {
    return 'destructive'
  }
  return 'warning'
}
