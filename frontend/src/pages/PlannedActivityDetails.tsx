import { Fragment, useEffect, useState, type FormEvent } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, Check, CheckCircle2, Edit2, Loader2, Plus, RotateCcw, Trash2, X, XCircle } from 'lucide-react'

import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import {
  closeTask,
  createTask,
  deleteStage,
  deleteTask,
  fetchStudentStages,
  fetchStudentTasks,
  reopenTask,
  reportTaskDone,
  type Stage,
  type Task,
  type TaskStatus,
  updateTask,
  updateStage,
} from '@/services/workPlans'

const TASK_STATUS_LABELS: Record<TaskStatus, string> = {
  pending: 'Pendente',
  reported_done: 'Informada como concluída',
  closed: 'Fechada',
}

const TASK_STATUS_VARIANTS: Record<TaskStatus, 'neutral' | 'warning' | 'success'> = {
  pending: 'neutral',
  reported_done: 'warning',
  closed: 'success',
}

export default function PlannedActivityDetails({
  readOnly = false,
  actorRole = 'advisor',
  actorId = 'advisor-1',
}: {
  readOnly?: boolean
  actorRole?: 'student' | 'advisor' | 'coordinator'
  actorId?: string
}) {
  const navigate = useNavigate()
  const { enrollment, stageId } = useParams<{ enrollment: string; stageId: string }>()
  const [stage, setStage] = useState<Stage | null>(null)
  const [tasks, setTasks] = useState<Task[]>([])
  const [subtaskTitle, setSubtaskTitle] = useState('')
  const [editingTaskId, setEditingTaskId] = useState<string | null>(null)
  const [editingTaskTitle, setEditingTaskTitle] = useState('')
  const [stageTitle, setStageTitle] = useState('')
  const [isEditingTitle, setIsEditingTitle] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  useEffect(() => {
    let active = true

    async function loadData() {
      try {
        if (!enrollment || !stageId) {
          return
        }
        const [loadedStages, loadedTasks] = await Promise.all([
          fetchStudentStages(enrollment),
          fetchStudentTasks(enrollment),
        ])
        if (active) {
          const foundStage = loadedStages.find((candidate) => candidate.stage_id === stageId)
          setStage(foundStage ?? null)
          setTasks(loadedTasks.filter((task) => task.stage_id === stageId))
          if (foundStage) {
            setStageTitle(foundStage.title)
          }
        }
      } catch (err: unknown) {
        if (active) {
          setError(err instanceof Error ? err.message : 'Erro ao carregar atividade.')
        }
      } finally {
        if (active) {
          setIsLoading(false)
        }
      }
    }

    void loadData()

    return () => {
      active = false
    }
  }, [enrollment, stageId])

  async function handleSaveSubtask(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setSuccess(null)

    if (!enrollment || !stageId) {
      return
    }
    if (!subtaskTitle.trim()) {
      setError('Informe o título da subtarefa.')
      return
    }

    setIsSubmitting(true)
    try {
      const savedTask = await createTask(stageId, subtaskTitle.trim())
      setTasks((current) => [...current, savedTask])
      setSubtaskTitle('')
      setSuccess('Subtarefa adicionada.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao criar subtarefa.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleUpdateSubtask(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setSuccess(null)

    if (!editingTaskId || !editingTaskTitle.trim()) {
      setError('Informe o novo título da subtarefa.')
      return
    }

    const foundTask = tasks.find((candidate) => candidate.task_id === editingTaskId)
    if (!foundTask) return

    setIsSubmitting(true)
    try {
      const savedTask = await updateTask(editingTaskId, editingTaskTitle.trim())
      setTasks((current) => current.map((task) => (task.task_id === savedTask.task_id ? savedTask : task)))
      setEditingTaskId(null)
      setEditingTaskTitle('')
      setSuccess('Subtarefa atualizada.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao atualizar subtarefa.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleReportTaskDone(task: Task) {
    setError(null)
    setSuccess(null)
    setIsSubmitting(true)
    try {
      const savedTask = await reportTaskDone(task.task_id, actorId)
      setTasks((current) => current.map((candidate) => (candidate.task_id === savedTask.task_id ? savedTask : candidate)))
      setSuccess('Subtarefa informada como concluída.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao informar subtarefa como concluída.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleCloseTask(task: Task) {
    setError(null)
    setSuccess(null)
    setIsSubmitting(true)
    try {
      const savedTask = await closeTask(task.task_id, actorId)
      setTasks((current) => current.map((candidate) => (candidate.task_id === savedTask.task_id ? savedTask : candidate)))
      setSuccess('Subtarefa fechada.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao fechar subtarefa.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleReopenTask(task: Task) {
    setError(null)
    setSuccess(null)
    setIsSubmitting(true)
    try {
      const savedTask = await reopenTask(task.task_id, actorId)
      setTasks((current) => current.map((candidate) => (candidate.task_id === savedTask.task_id ? savedTask : candidate)))
      setSuccess('Subtarefa reaberta.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao reabrir subtarefa.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleDeleteTask(taskId: string) {
    setError(null)
    setSuccess(null)
    setIsSubmitting(true)
    try {
      await deleteTask(taskId)
      setTasks((current) => current.filter((task) => task.task_id !== taskId))
      setSuccess('Subtarefa excluída.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao excluir subtarefa.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleUpdateStageTitle(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setSuccess(null)
    if (!stageId || !stageTitle.trim()) {
      setError('Informe o título da atividade.')
      return
    }
    if (!stage) {
      setError('Atividade não encontrada.')
      return
    }

    setIsSubmitting(true)
    try {
      const savedStage = await updateStage(stageId, stageTitle.trim())
      setStage(savedStage)
      setIsEditingTitle(false)
      setSuccess('Atividade atualizada.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao atualizar atividade.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleDeleteStage() {
    if (!stageId) {
      return
    }
    setError(null)
    setSuccess(null)
    setIsSubmitting(true)
    try {
      await deleteStage(stageId)
      navigate(`/students/${enrollment}/work-plan`)
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao excluir atividade.')
      setIsSubmitting(false)
    }
  }

  if (isLoading) {
    return (
      <main className="flex h-80 items-center justify-center">
        <Loader2 className="size-8 animate-spin text-primary" />
      </main>
    )
  }

  if (!enrollment || !stageId || !stage) {
    return (
      <main className="w-full space-y-4 p-6">
        <Button variant="ghost" onClick={() => navigate(`/students/${enrollment}/work-plan`)}>
          <ArrowLeft className="size-4" />
          Voltar ao plano
        </Button>
        <Card className="p-4 text-muted-foreground">Atividade não encontrada.</Card>
        </main>
      )
  }

  return (
    <main className="w-full space-y-5 p-6">
      <div className="flex items-center justify-between gap-3">
        <div className="space-y-2">
          <Button variant="ghost" onClick={() => navigate(`/students/${enrollment}/work-plan`)}>
            <ArrowLeft className="size-4" />
            Voltar
          </Button>
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <h1 className="mt-2 text-headline-medium font-heading">{isEditingTitle ? stageTitle : stage.title}</h1>
              <p className="text-body-medium text-muted-foreground">Atividade prevista com subtarefas associadas.</p>
            </div>
            {!readOnly && (
              <div className="flex gap-2">
                <Button
                  variant="ghost"
                  size="icon-sm"
                  aria-label="Editar atividade"
                  onClick={() => {
                    setIsEditingTitle((isCurrentlyEditing) => {
                      if (!isCurrentlyEditing) {
                        setStageTitle(stage.title)
                      }
                      return !isCurrentlyEditing
                    })
                  }}
                >
                  <Edit2 className="size-4" />
                </Button>
                <Button
                  variant="ghost"
                  size="icon-sm"
                  aria-label="Excluir atividade"
                  onClick={() => void handleDeleteStage()}
                  disabled={isSubmitting}
                >
                  <Trash2 className="size-4" />
                </Button>
              </div>
            )}
          </div>
        </div>
      </div>

      {error && (
        <Alert variant="destructive">
          <XCircle className="size-4" />
          <AlertTitle>Atenção</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {success && (
        <Alert className="bg-success-bg text-success-foreground">
          <CheckCircle2 className="size-4" />
          <AlertTitle>Sucesso</AlertTitle>
          <AlertDescription>{success}</AlertDescription>
        </Alert>
      )}

      {!readOnly && isEditingTitle && (
        <Card className="bg-primary-container/20">
          <CardHeader>
            <CardTitle>Editar atividade</CardTitle>
            <CardDescription>Renomeie a atividade ou remova-a do plano.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <form className="grid gap-2 md:grid-cols-[1fr_auto] md:items-end" onSubmit={handleUpdateStageTitle}>
              <div className="grid gap-2">
                <Label htmlFor="planned-activity-title">Nome da atividade</Label>
                <Input
                  id="planned-activity-title"
                  value={stageTitle}
                  onChange={(event) => setStageTitle(event.target.value)}
                  placeholder="Digite o nome da atividade"
                />
              </div>
              <div className="flex items-center gap-2">
                <Button type="submit" size="icon" disabled={isSubmitting}>
                  <Check className="size-4" />
                </Button>
                <Button
                  variant="ghost"
                  size="icon"
                  type="button"
                  onClick={() => {
                    setIsEditingTitle(false)
                    setStageTitle(stage.title)
                  }}
                  disabled={isSubmitting}
                >
                  <X className="size-4" />
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {!readOnly && (
        <Card>
          <CardHeader>
            <CardTitle>Nova subtarefa</CardTitle>
            <CardDescription>Adicione uma subtarefa para esta atividade.</CardDescription>
          </CardHeader>
          <CardContent>
            <form className="grid gap-2 sm:grid-cols-[1fr_auto] sm:items-end" onSubmit={handleSaveSubtask}>
              <div className="grid gap-2">
                <Label htmlFor="subtask-title">Subtarefa</Label>
                <Input
                  id="subtask-title"
                  value={subtaskTitle}
                  onChange={(event) => setSubtaskTitle(event.target.value)}
                  placeholder="Ex: revisar introdução"
                />
              </div>
              <Button type="submit" disabled={isSubmitting}>
                <Plus className="size-4" />
                Adicionar
              </Button>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Subtarefas</CardTitle>
          <CardDescription>Marque as concluídas para acompanhar o avanço.</CardDescription>
        </CardHeader>
        <CardContent>
          {tasks.length === 0 ? (
            <p className="text-body-small text-muted-foreground">Nenhuma subtarefa adicionada ainda.</p>
          ) : (
            <Table>
              <TableHeader className="bg-secondary-container/70">
                <TableRow>
                  <TableHead>Subtarefa</TableHead>
                  <TableHead>Status</TableHead>
                  {!readOnly && <TableHead className="text-right">Ação</TableHead>}
                </TableRow>
              </TableHeader>
              <TableBody>
                {tasks.map((task) => (
                  <Fragment key={task.task_id}>
                    <TableRow>
                      <TableCell className="font-medium">
                        {editingTaskId === task.task_id ? (
                          <form className="grid gap-2 sm:grid-cols-[1fr_auto] sm:items-end" onSubmit={handleUpdateSubtask}>
                            <Input
                              value={editingTaskTitle}
                              onChange={(event) => setEditingTaskTitle(event.target.value)}
                              placeholder="Editar título da subtarefa"
                            />
                            <div className="flex gap-2">
                              <Button type="submit" size="sm" disabled={isSubmitting}>
                                Salvar
                              </Button>
                              <Button
                                type="button"
                                size="sm"
                                variant="ghost"
                                onClick={() => {
                                  setEditingTaskId(null)
                                  setEditingTaskTitle('')
                                }}
                              >
                                Cancelar
                              </Button>
                            </div>
                          </form>
                        ) : (
                          task.title
                        )}
                      </TableCell>
                      <TableCell>
                        <div className="flex flex-wrap items-center gap-2">
                          <Badge variant={TASK_STATUS_VARIANTS[task.status]}>{TASK_STATUS_LABELS[task.status]}</Badge>
                          {actorRole === 'student' && task.status === 'pending' && (
                            <Button
                              type="button"
                              variant="ghost"
                              size="sm"
                              onClick={() => void handleReportTaskDone(task)}
                              disabled={isSubmitting}
                            >
                              <CheckCircle2 className="size-4" />
                              Informar concluída
                            </Button>
                          )}
                          {actorRole === 'advisor' && task.status === 'reported_done' && (
                            <Button
                              type="button"
                              variant="ghost"
                              size="sm"
                              onClick={() => void handleCloseTask(task)}
                              disabled={isSubmitting}
                            >
                              <CheckCircle2 className="size-4" />
                              Fechar
                            </Button>
                          )}
                          {actorRole === 'advisor' && (task.status === 'reported_done' || task.status === 'closed') && (
                            <Button
                              type="button"
                              variant="ghost"
                              size="sm"
                              onClick={() => void handleReopenTask(task)}
                              disabled={isSubmitting}
                            >
                              <RotateCcw className="size-4" />
                              Reabrir
                            </Button>
                          )}
                        </div>
                      </TableCell>
                      {!readOnly && (
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-1">
                            <Button
                              variant="ghost"
                              size="icon-sm"
                              aria-label="Editar subtarefa"
                              onClick={() => {
                                setEditingTaskId(task.task_id)
                                setEditingTaskTitle(task.title)
                              }}
                            >
                              <Edit2 className="size-4" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="icon-sm"
                              aria-label="Excluir subtarefa"
                              onClick={() => void handleDeleteTask(task.task_id)}
                              disabled={isSubmitting}
                            >
                              <Trash2 className="size-4" />
                            </Button>
                          </div>
                        </TableCell>
                      )}
                    </TableRow>
                  </Fragment>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </main>
  )
}
