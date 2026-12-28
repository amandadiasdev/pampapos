import { useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { CheckCircle2, ChevronDown, Edit2, Loader2, Plus, ShieldAlert, Trash2, XCircle } from 'lucide-react'

import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { Textarea } from '@/components/ui/textarea'
import {
  addPlannedActivity,
  closeTask,
  createStage,
  createTask,
  createWorkPlan,
  deleteStage,
  deleteTask,
  fetchStageCompletion,
  fetchStudentStages,
  fetchStudentTasks,
  fetchWorkPlan,
  removePlannedActivity,
  reopenTask,
  reportTaskDone,
  SpecialRegimeWorkPlanError,
  type PlannedActivity,
  type Stage,
  type StageCompletion,
  type StudyPlan,
  type Task,
  type WorkPlan,
  updateStage,
  updateTask,
  updateWorkPlan,
} from '@/services/workPlans'
import { getProgramConfig } from '@/services/programConfig'
import { getWorkPlanTemplates } from '@/features/work-plan/workPlanTemplateService'
import type { WorkPlanTemplate } from '@/features/work-plan/workPlanTemplateTypes'

const STAGE_COMPLETION_LABELS: Record<StageCompletion['status'], string> = {
  pending: 'Pendente',
  awaiting_review: 'Aguardando fechamento do orientador',
  fulfilled: 'Cumprida',
}

const STAGE_COMPLETION_VARIANTS: Record<StageCompletion['status'], 'neutral' | 'warning' | 'success'> = {
  pending: 'neutral',
  awaiting_review: 'warning',
  fulfilled: 'success',
}

const DEFAULT_STUDY_PLAN: StudyPlan = {
  course_name: 'Mestrado Profissional em Engenharia de Software',
  research_line: '',
  entry_semester: '',
  expected_completion_semester: '',
  planned_activities: [
    { name: 'Otimização e Complexidade de Algoritmos', credits: 4, expected_semester: '' },
    { name: 'Engenharia de Software Experimental', credits: 4, expected_semester: '' },
    { name: 'Desenvolvimento de Software', credits: 4, expected_semester: '' },
    { name: 'Estágio Supervisionado de Docência', credits: 0, expected_semester: '' },
    { name: 'Exame de Proficiência de Língua Estrangeira', credits: 0, expected_semester: '' },
    { name: 'Exame de Qualificação', credits: 0, expected_semester: '' },
    { name: 'Defesa de Dissertação', credits: 0, expected_semester: '' },
  ],
  other_activities: [],
  target_venues: [],
  research_theme: '',
}

type DeleteTarget =
  | { kind: 'planned_activity'; index: number; label: string }
  | { kind: 'stage'; id: string; label: string }
  | { kind: 'task'; id: string; label: string }

export default function WorkPlanPage({
  enrollment,
  readOnly = false,
  embedded = false,
  actorRole = 'advisor',
  actorId = 'advisor-1',
}: {
  enrollment: string
  readOnly?: boolean
  embedded?: boolean
  actorRole?: 'student' | 'advisor' | 'coordinator'
  actorId?: string
}) {
  const canEdit = !readOnly
  const canManagePlannedActivities = actorRole === 'advisor' || actorRole === 'coordinator'
  const [workPlan, setWorkPlan] = useState<WorkPlan | null>(null)
  const [workPlanTemplates, setWorkPlanTemplates] = useState<WorkPlanTemplate[]>([])
  const [isChoosingTemplate, setIsChoosingTemplate] = useState(true)
  const [selectedTemplateId, setSelectedTemplateId] = useState<string | null>(null)
  const [stages, setStages] = useState<Stage[]>([])
  const [tasks, setTasks] = useState<Task[]>([])
  const [stageCompletions, setStageCompletions] = useState<Record<string, StageCompletion['status']>>({})
  const [researchLines, setResearchLines] = useState<string[]>([])
  const [studyPlan, setStudyPlan] = useState<StudyPlan>(DEFAULT_STUDY_PLAN)
  const [targetVenuesText, setTargetVenuesText] = useState('')
  const [activityTitle, setActivityTitle] = useState('')
  const [editingActivityId, setEditingActivityId] = useState<string | null>(null)
  const [openStageIds, setOpenStageIds] = useState<Set<string>>(new Set())
  const [taskDrafts, setTaskDrafts] = useState<Record<string, string>>({})
  const [addingTaskStageId, setAddingTaskStageId] = useState<string | null>(null)
  const [editingTaskId, setEditingTaskId] = useState<string | null>(null)
  const [editingTaskTitle, setEditingTaskTitle] = useState('')
  const [editingPlannedActivityIndex, setEditingPlannedActivityIndex] = useState<number | null>(null)
  const [newPlannedActivity, setNewPlannedActivity] = useState({ name: '', credits: 0, expected_semester: '' })
  const [isAddPlannedActivityOpen, setIsAddPlannedActivityOpen] = useState(false)
  const [isLoading, setIsLoading] = useState(true)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isEditingPlanData, setIsEditingPlanData] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)
  const [isSpecialRegime, setIsSpecialRegime] = useState(false)
  const [deleteTarget, setDeleteTarget] = useState<DeleteTarget | null>(null)

  useEffect(() => {
    let active = true

    async function loadData() {
      try {
        const loadedConfig = await getProgramConfig()
        const loadedWorkPlan = await fetchWorkPlan(enrollment)
        const loadedStages = await fetchStudentStages(enrollment)
        const loadedTasks = await fetchStudentTasks(enrollment)
        if (active) {
          setResearchLines(loadedConfig.research_lines)
          if (loadedWorkPlan) {
            const loadedStudyPlan = normalizeStudyPlan(loadedWorkPlan.study_plan)
            setWorkPlan(loadedWorkPlan)
            setStudyPlan(loadedStudyPlan)
            setTargetVenuesText(loadedStudyPlan.target_venues.join('\n'))
            setIsChoosingTemplate(false)
          } else if (!readOnly) {
            setWorkPlanTemplates(await getWorkPlanTemplates())
          }
          setStages(loadedStages)
          setTasks(loadedTasks)
          setOpenStageIds(new Set(loadedStages.slice(0, 1).map((stage) => stage.stage_id)))
        }
        const completionEntries = await Promise.all(
          loadedStages.map(async (stage) => [stage.stage_id, (await fetchStageCompletion(stage.stage_id)).status] as const),
        )
        if (active) {
          setStageCompletions(Object.fromEntries(completionEntries))
        }
      } catch (err: unknown) {
        if (active) {
          if (err instanceof SpecialRegimeWorkPlanError) {
            setIsSpecialRegime(true)
          } else {
            setError(err instanceof Error ? err.message : 'Erro ao carregar plano de estudos.')
          }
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
  }, [enrollment, readOnly])

  async function handleSaveWorkPlan(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setSuccess(null)

    if (!studyPlan.entry_semester.trim() || !studyPlan.expected_completion_semester.trim()) {
      setError('Informe o semestre de ingresso e o semestre previsto de conclusão.')
      return
    }

    setIsSubmitting(true)
    try {
      const planToSave = {
        ...studyPlan,
        target_venues: linesFromText(targetVenuesText),
      }
      const savedWorkPlan = workPlan
        ? await updateWorkPlan(enrollment, 'Plano de estudos', planToSave)
        : await createWorkPlan(enrollment, 'Plano de estudos', planToSave, selectedTemplateId)
      const [savedStages, savedTasks] = await Promise.all([
        fetchStudentStages(enrollment),
        fetchStudentTasks(enrollment),
      ])
      setWorkPlan(savedWorkPlan)
      setStudyPlan(normalizeStudyPlan(savedWorkPlan.study_plan))
      setTargetVenuesText(normalizeStudyPlan(savedWorkPlan.study_plan).target_venues.join('\n'))
      setStages(savedStages)
      setTasks(savedTasks)
      setIsChoosingTemplate(false)
      setIsEditingPlanData(false)
      setSuccess(workPlan ? 'Plano de estudos salvo.' : 'Plano de estudos criado.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao salvar plano de estudos.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleSavePlannedActivity(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setSuccess(null)

    if (!activityTitle.trim()) {
      setError('Informe o título da atividade.')
      return
    }

    if (!workPlan) {
      setError('Crie um plano de estudos antes de adicionar uma atividade prevista.')
      return
    }

    setIsSubmitting(true)
    try {
      const savedActivity = editingActivityId
        ? await updateStage(editingActivityId, activityTitle.trim())
        : await createStage(workPlan.work_plan_id, activityTitle.trim())
      setStages((current) =>
        editingActivityId === null
          ? [...current, savedActivity]
          : current.map((stage) => (stage.stage_id === savedActivity.stage_id ? savedActivity : stage)),
      )
      setActivityTitle('')
      setEditingActivityId(null)
      setSuccess(editingActivityId ? 'Atividade atualizada.' : 'Atividade prevista adicionada.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao salvar atividade prevista.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleDeletePlannedActivity(stageId: string) {
    setError(null)
    setSuccess(null)
    setIsSubmitting(true)

    try {
      await deleteStage(stageId)
      setStages((current) => current.filter((stage) => stage.stage_id !== stageId))
      setTasks((current) => current.filter((task) => task.stage_id !== stageId))
      if (editingActivityId === stageId) {
        setEditingActivityId(null)
        setActivityTitle('')
      }
      setSuccess('Atividade prevista excluída.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao excluir atividade prevista.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleAddTask(stageId: string) {
    const title = (taskDrafts[stageId] ?? '').trim()
    if (!title) {
      setError('Informe o título da tarefa.')
      return
    }

    setIsSubmitting(true)
    setError(null)
    try {
      const task = await createTask(stageId, title)
      setTasks((current) => [...current, task])
      setTaskDrafts((current) => ({ ...current, [stageId]: '' }))
      setAddingTaskStageId(null)
      setOpenStageIds((current) => new Set(current).add(stageId))
      setSuccess('Tarefa adicionada.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao adicionar tarefa.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleUpdateTask(taskId: string) {
    const title = editingTaskTitle.trim()
    if (!title) {
      setError('Informe o título da tarefa.')
      return
    }

    setIsSubmitting(true)
    setError(null)
    try {
      const task = await updateTask(taskId, title)
      setTasks((current) => current.map((currentTask) => (currentTask.task_id === task.task_id ? task : currentTask)))
      setEditingTaskId(null)
      setEditingTaskTitle('')
      setSuccess('Tarefa atualizada.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao atualizar tarefa.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleDeleteTask(taskId: string) {
    setIsSubmitting(true)
    setError(null)
    try {
      await deleteTask(taskId)
      setTasks((current) => current.filter((task) => task.task_id !== taskId))
      setSuccess('Tarefa removida.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao remover tarefa.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleToggleTask(task: Task) {
    const isStudentReport = actorRole === 'student' && task.status === 'pending'
    const isAdvisorTransition = actorRole !== 'student' && task.status !== 'pending'
    if (!isStudentReport && !isAdvisorTransition) {
      return
    }

    setIsSubmitting(true)
    setError(null)
    setSuccess(null)

    try {
      const updatedTask = isStudentReport
        ? await reportTaskDone(task.task_id, actorId)
        : task.status === 'closed'
          ? await reopenTask(task.task_id, actorId)
          : await closeTask(task.task_id, actorId)
      const stageCompletion = await fetchStageCompletion(task.stage_id)
      setTasks((current) =>
        current.map((currentTask) => (currentTask.task_id === updatedTask.task_id ? updatedTask : currentTask)),
      )
      setStageCompletions((current) => ({
        ...current,
        [task.stage_id]: stageCompletion.status,
      }))
      setSuccess(updatedTask.status === 'closed' ? 'Tarefa concluída.' : 'Tarefa atualizada.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao atualizar tarefa.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleAddPlannedActivity(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setSuccess(null)

    if (!newPlannedActivity.name.trim() || !newPlannedActivity.expected_semester.trim()) {
      setError('Informe o nome e o semestre previsto do componente.')
      return
    }

    setIsSubmitting(true)
    try {
      const createdActivity = await addPlannedActivity(enrollment, newPlannedActivity, actorId)
      setStudyPlan((current) => ({
        ...current,
        planned_activities: [...current.planned_activities, createdActivity],
      }))
      setNewPlannedActivity({ name: '', credits: 0, expected_semester: '' })
      setIsAddPlannedActivityOpen(false)
      setSuccess('Componente previsto adicionado.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao adicionar componente previsto.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleRemovePlannedActivity(activityId: string) {
    setError(null)
    setSuccess(null)
    setIsSubmitting(true)

    try {
      await removePlannedActivity(enrollment, activityId, actorId)
      setStudyPlan((current) => ({
        ...current,
        planned_activities: current.planned_activities.filter((activity) => activity.activity_id !== activityId),
      }))
      setSuccess('Componente previsto removido.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao remover componente previsto.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleRemovePlannedActivityRow(index: number) {
    const activity = studyPlan.planned_activities[index]
    if (activity.activity_id) {
      await handleRemovePlannedActivity(activity.activity_id)
      return
    }
    // Draft row from a plan not yet created: nothing persisted, just drop it locally.
    setStudyPlan((current) => ({
      ...current,
      planned_activities: current.planned_activities.filter((_, currentIndex) => currentIndex !== index),
    }))
  }

  async function handleSaveInlineStudyPlan() {
    setError(null)
    setSuccess(null)

    if (!workPlan) {
      setEditingPlannedActivityIndex(null)
      return
    }

    setIsSubmitting(true)
    try {
      const planToSave = {
        ...studyPlan,
        target_venues: linesFromText(targetVenuesText),
      }
      const savedWorkPlan = await updateWorkPlan(enrollment, 'Plano de estudos', planToSave)
      const savedStudyPlan = normalizeStudyPlan(savedWorkPlan.study_plan)
      setWorkPlan(savedWorkPlan)
      setStudyPlan(savedStudyPlan)
      setTargetVenuesText(savedStudyPlan.target_venues.join('\n'))
      setEditingPlannedActivityIndex(null)
      setSuccess('Plano de estudos salvo.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao salvar plano de estudos.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleConfirmDelete() {
    if (!deleteTarget) {
      return
    }

    if (deleteTarget.kind === 'planned_activity') {
      await handleRemovePlannedActivityRow(deleteTarget.index)
    }

    if (deleteTarget.kind === 'stage') {
      await handleDeletePlannedActivity(deleteTarget.id)
    }

    if (deleteTarget.kind === 'task') {
      await handleDeleteTask(deleteTarget.id)
    }

    setDeleteTarget(null)
  }

  const Root = embedded ? 'section' : 'main'
  const rootClassName = embedded ? 'w-full space-y-4' : 'w-full max-w-4xl space-y-4'
  const plannedActivities = studyPlan.planned_activities
  const totalPlannedCredits = plannedActivities.reduce((total, activity) => total + Number(activity.credits || 0), 0)
  const fulfilledStages = Object.values(stageCompletions).filter((status) => status === 'fulfilled').length
  const awaitingReviewStages = Object.values(stageCompletions).filter((status) => status === 'awaiting_review').length

  if (isSpecialRegime) {
    return (
      <Root className={rootClassName}>
        <Card>
          <CardHeader>
            <CardTitle>Discente especial</CardTitle>
            <CardDescription>
              Discente especial cursa disciplinas isoladas no PPGES e não possui plano de estudos.
            </CardDescription>
          </CardHeader>
        </Card>
      </Root>
    )
  }

  return (
    <Root className={rootClassName}>
      {!embedded && (
        <header className="flex items-center justify-between gap-3">
          <div>
            <h1 className="text-base font-semibold text-[#1B1B1F]">Plano de trabalho</h1>
            <p className="text-xs text-[#44474F]">
              {readOnly
                ? `Acompanhe o percurso acadêmico previsto para a matrícula ${enrollment}.`
                : `Registre o percurso acadêmico previsto para a matrícula ${enrollment}.`}
            </p>
          </div>
          {!readOnly && workPlan && !isEditingPlanData && (
            <Button type="button" variant="outline" size="sm" onClick={() => setIsEditingPlanData(true)}>
              <Edit2 className="size-4" />
              Editar dados do plano
            </Button>
          )}
        </header>
      )}

      {actorRole === 'coordinator' && (
        <div className="flex items-start gap-2.5 rounded-lg border border-[#E1730A]/40 bg-[#FFDDB7] p-3">
          <ShieldAlert className="mt-0.5 size-4 shrink-0 text-[#855400]" />
          <p className="text-xs text-[#855400]">
            <strong>Modo de intervenção - Coordenação.</strong> Você está editando o plano de trabalho de um discente. Esta ação é registrada em auditoria.
          </p>
        </div>
      )}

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

      {!readOnly && !workPlan && isChoosingTemplate && (
        <Card>
          <CardHeader>
            <CardTitle>Como deseja iniciar o plano de estudos?</CardTitle>
            <CardDescription>
              Escolha uma estrutura inicial. Depois da criação, o orientador poderá editar, remover e adicionar qualquer item.
            </CardDescription>
          </CardHeader>
          <CardContent className="grid gap-4 md:grid-cols-2">
            {workPlanTemplates.map((template) => (
              <button
                key={template.work_plan_template_id}
                type="button"
                className="rounded-lg border border-primary/30 bg-primary-container/40 p-5 text-left transition hover:bg-primary-container focus-visible:outline-none focus-visible:ring-3 focus-visible:ring-ring"
                onClick={() => {
                  setSelectedTemplateId(template.work_plan_template_id)
                  setIsChoosingTemplate(false)
                }}
              >
                <span className="block text-title-medium text-on-surface">{template.title}</span>
                <span className="mt-2 block text-body-medium text-muted-foreground">{template.description || 'Estrutura inicial do plano de estudos.'}</span>
                <span className="mt-4 block text-label-large text-primary">Usar este modelo</span>
              </button>
            ))}
            <button
              type="button"
              className="rounded-lg border border-dashed border-outline bg-surface-container-low p-5 text-left transition hover:bg-surface-container focus-visible:outline-none focus-visible:ring-3 focus-visible:ring-ring"
              onClick={() => {
                setSelectedTemplateId(null)
                setIsChoosingTemplate(false)
              }}
            >
              <span className="block text-title-medium text-on-surface">Começar em branco</span>
              <span className="mt-2 block text-body-medium text-muted-foreground">Crie apenas os dados iniciais e monte as etapas manualmente.</span>
              <span className="mt-4 block text-label-large text-primary">Criar plano em branco</span>
            </button>
          </CardContent>
        </Card>
      )}

      {(workPlan || readOnly) && (
        <StudyPlanSummary
          studyPlan={studyPlan}
          action={null}
        />
      )}

      <div className="grid grid-cols-3 gap-3">
        <StatCard label="Créditos previstos no plano" value={totalPlannedCredits} color="#315CAA" />
        <StatCard label="Atividades concluídas" value={`${fulfilledStages}/${stages.length}`} color="#006D3F" />
        <StatCard label="Subtasks aguardando revisão" value={awaitingReviewStages} color="#E1730A" />
      </div>

      {!readOnly && ((workPlan && isEditingPlanData) || (!workPlan && !isChoosingTemplate)) && (
        <Card className="border border-[#E9E7EC] bg-white">
          <CardHeader className="p-4">
            <CardTitle className="text-sm font-semibold text-[#1B1B1F]">{workPlan ? 'Editar dados do plano' : 'Criar plano de trabalho'}</CardTitle>
            <CardDescription className="text-xs text-[#44474F]">Preencha o formulário oficial da disciplina e do plano.</CardDescription>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <form className="space-y-4" onSubmit={handleSaveWorkPlan}>
              <div className="grid gap-4 rounded-lg border border-[#E9E7EC] bg-[#FAF8FD] p-4 md:grid-cols-2">
                <StudyPlanInput
                  id="course-name"
                  label="Curso"
                  value={studyPlan.course_name}
                  onChange={(courseName) => setStudyPlan({ ...studyPlan, course_name: courseName })}
                  placeholder="Mestrado Profissional em Engenharia de Software"
                />
                <div className="grid gap-2">
                  <Label htmlFor="research-line">Linha de pesquisa</Label>
                  <Select
                    value={studyPlan.research_line}
                    onValueChange={(researchLine) => setStudyPlan({ ...studyPlan, research_line: researchLine })}
                  >
                    <SelectTrigger id="research-line">
                      <SelectValue placeholder="Selecione a linha de pesquisa" />
                    </SelectTrigger>
                    <SelectContent>
                      {researchLines.length === 0 ? (
                        <SelectItem value="no-research-lines" disabled>
                          Nenhuma linha cadastrada
                        </SelectItem>
                      ) : (
                        researchLines.map((researchLine) => (
                          <SelectItem key={researchLine} value={researchLine}>
                            {researchLine}
                          </SelectItem>
                        ))
                      )}
                    </SelectContent>
                  </Select>
                </div>
                <StudyPlanInput
                  id="entry-semester"
                  label="Semestre de ingresso"
                  value={studyPlan.entry_semester}
                  onChange={(entrySemester) => setStudyPlan({ ...studyPlan, entry_semester: entrySemester })}
                  placeholder="2026/1"
                />
                <StudyPlanInput
                  id="completion-semester"
                  label="Semestre previsto de conclusão"
                  value={studyPlan.expected_completion_semester}
                  onChange={(expectedSemester) =>
                    setStudyPlan({ ...studyPlan, expected_completion_semester: expectedSemester })
                  }
                  placeholder="2028/1"
                />
              </div>

              <div className="overflow-hidden rounded-md border border-[#E9E7EC] bg-white">
                <Table>
                  <TableHeader className="bg-[#FAF8FD]">
                    <TableRow>
                      <TableHead>Disciplina/atividade</TableHead>
                      <TableHead>Créditos</TableHead>
                      <TableHead>Semestre previsto</TableHead>
                      {canManagePlannedActivities && <TableHead className="text-right">Ação</TableHead>}
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {plannedActivities.map((activity, index) => (
                      <TableRow key={activity.activity_id ?? `${activity.name}-${index}`}>
                        <TableCell>
                          <Input
                            value={activity.name}
                            onChange={(event) => updatePlannedActivity(index, 'name', event.target.value)}
                          />
                        </TableCell>
                        <TableCell>
                          <Input
                            type="number"
                            min="0"
                            value={activity.credits}
                            onChange={(event) => updatePlannedActivity(index, 'credits', Number(event.target.value))}
                          />
                        </TableCell>
                        <TableCell>
                          <Input
                            value={activity.expected_semester}
                            onChange={(event) => updatePlannedActivity(index, 'expected_semester', event.target.value)}
                            placeholder="2026/2"
                          />
                        </TableCell>
                        {canManagePlannedActivities && (
                          <TableCell className="text-right">
                            <Button
                              type="button"
                              variant="ghost"
                              size="icon-sm"
                              aria-label="Remover componente previsto"
                              disabled={isSubmitting}
                              onClick={() =>
                                setDeleteTarget({
                                  kind: 'planned_activity',
                                  index,
                                  label: activity.name || 'componente previsto',
                                })
                              }
                            >
                              <Trash2 className="size-4" />
                            </Button>
                          </TableCell>
                        )}
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>

              {canManagePlannedActivities && (
                <>
                  <Button type="button" size="icon-sm" aria-label="Adicionar disciplina/componente" onClick={() => setIsAddPlannedActivityOpen(true)}>
                    <Plus className="size-4" />
                  </Button>

                  <Dialog
                    open={isAddPlannedActivityOpen}
                    onOpenChange={(open) => {
                      setIsAddPlannedActivityOpen(open)
                      if (!open) {
                        setNewPlannedActivity({ name: '', credits: 0, expected_semester: '' })
                      }
                    }}
                  >
                    <DialogContent>
                      <DialogHeader>
                        <DialogTitle>Adicionar disciplina/componente</DialogTitle>
                        <DialogDescription>
                          Informe a disciplina ou componente previsto, os créditos e o semestre esperado.
                        </DialogDescription>
                      </DialogHeader>

                      <form onSubmit={handleAddPlannedActivity}>
                        <div className="space-y-4 py-2">
                          <div className="grid gap-2">
                            <Label htmlFor="new-planned-activity-name">Disciplina/componente</Label>
                            <Input
                              id="new-planned-activity-name"
                              value={newPlannedActivity.name}
                              onChange={(event) =>
                                setNewPlannedActivity({ ...newPlannedActivity, name: event.target.value })
                              }
                              placeholder="Ex: Sistemas Distribuídos"
                            />
                          </div>
                          <div className="grid gap-2">
                            <Label htmlFor="new-planned-activity-credits">Créditos</Label>
                            <Input
                              id="new-planned-activity-credits"
                              type="number"
                              min="0"
                              value={newPlannedActivity.credits}
                              onChange={(event) =>
                                setNewPlannedActivity({ ...newPlannedActivity, credits: Number(event.target.value) })
                              }
                            />
                          </div>
                          <div className="grid gap-2">
                            <Label htmlFor="new-planned-activity-semester">Semestre previsto</Label>
                            <Input
                              id="new-planned-activity-semester"
                              value={newPlannedActivity.expected_semester}
                              onChange={(event) =>
                                setNewPlannedActivity({ ...newPlannedActivity, expected_semester: event.target.value })
                              }
                              placeholder="2026/2"
                            />
                          </div>
                        </div>

                        <DialogFooter>
                          <Button variant="ghost" type="button" onClick={() => setIsAddPlannedActivityOpen(false)}>
                            Cancelar
                          </Button>
                          <Button type="submit" disabled={isSubmitting}>
                            {isSubmitting && <Loader2 className="size-4 animate-spin" />}
                            Adicionar disciplina/componente
                          </Button>
                        </DialogFooter>
                      </form>
                    </DialogContent>
                  </Dialog>
                </>
              )}

              <div className="grid gap-4 rounded-lg border border-[#E9E7EC] bg-[#FAF8FD] p-4">
                <StudyPlanTextarea
                  id="target-venues"
                  label="Eventos e/ou periódicos de interesse"
                  value={targetVenuesText}
                  onChange={setTargetVenuesText}
                  placeholder="Um evento ou periódico por linha"
                />
                <StudyPlanTextarea
                  id="research-theme"
                  label="Tema provável da pesquisa"
                  value={studyPlan.research_theme}
                  onChange={(researchTheme) => setStudyPlan({ ...studyPlan, research_theme: researchTheme })}
                  placeholder="Ex: Avaliação experimental de agentes de IA no apoio à engenharia de requisitos"
                />
              </div>
              <Button type="submit" disabled={isSubmitting}>
                <Plus className="size-4" />
                {workPlan ? 'Salvar plano de estudos' : 'Criar plano de estudos'}
              </Button>
              {workPlan && (
                <Button type="button" variant="ghost" onClick={() => setIsEditingPlanData(false)}>
                  Cancelar
                </Button>
              )}
            </form>
          </CardContent>
        </Card>
      )}

      <section className="space-y-2">
        {canManagePlannedActivities && (
          <div className="flex justify-end">
            <Button
              type="button"
              variant="outline"
              size="icon-sm"
              aria-label="Adicionar disciplina/componente"
              onClick={() => setIsAddPlannedActivityOpen(true)}
              disabled={isSubmitting}
            >
              <Plus className="size-4" />
            </Button>
          </div>
        )}

        {plannedActivities.map((activity, index) => (
          <PlannedActivityRow
            key={activity.activity_id ?? `${activity.name}-${index}`}
            activity={activity}
            index={index}
            canManage={canManagePlannedActivities}
            isEditing={editingPlannedActivityIndex === index}
            isSubmitting={isSubmitting}
            onChange={updatePlannedActivity}
            onEdit={() => setEditingPlannedActivityIndex(index)}
            onCancelEdit={() => setEditingPlannedActivityIndex(null)}
            onSaveEdit={() => void handleSaveInlineStudyPlan()}
            onRemove={() =>
              setDeleteTarget({
                kind: 'planned_activity',
                index,
                label: activity.name || 'componente previsto',
              })
            }
          />
        ))}

        {isLoading ? (
          <div className="flex h-36 items-center justify-center rounded-lg border border-[#E9E7EC] bg-white">
            <Loader2 className="size-8 animate-spin text-primary" />
          </div>
        ) : stages.length === 0 ? (
          <Card className="p-4 text-sm text-[#44474F]">Nenhuma etapa cadastrada.</Card>
        ) : (
          stages.map((stage) => {
            const stageTasks = tasks.filter((task) => task.stage_id === stage.stage_id)
            const completedTasks = stageTasks.filter((task) => task.status === 'closed')
            const completionStatus = stageCompletions[stage.stage_id] ?? 'pending'
            const isOpen = openStageIds.has(stage.stage_id)
            return (
              <StageRow
                key={stage.stage_id}
                stage={stage}
                tasks={stageTasks}
                completedCount={completedTasks.length}
                completionStatus={completionStatus}
                enrollment={enrollment}
                canEdit={canEdit}
                canToggleTask={actorRole === 'student' || canEdit}
                isSubmitting={isSubmitting}
                isOpen={isOpen}
                onToggle={() => toggleStage(stage.stage_id)}
                onEdit={() => {
                  setEditingActivityId(stage.stage_id)
                  setActivityTitle(stage.title)
                }}
                onAddTask={() => {
                  setAddingTaskStageId(stage.stage_id)
                  setOpenStageIds((current) => new Set(current).add(stage.stage_id))
                }}
                onDelete={() =>
                  setDeleteTarget({
                    kind: 'stage',
                    id: stage.stage_id,
                    label: stage.title,
                  })
                }
                addingTaskStageId={addingTaskStageId}
                editingTaskId={editingTaskId}
                editingTaskTitle={editingTaskTitle}
                taskDraft={taskDrafts[stage.stage_id] ?? ''}
                onTaskDraftChange={(title) => setTaskDrafts((current) => ({ ...current, [stage.stage_id]: title }))}
                onAddTaskConfirm={() => void handleAddTask(stage.stage_id)}
                onAddTaskCancel={() => setAddingTaskStageId(null)}
                onTaskEditStart={(task) => {
                  setEditingTaskId(task.task_id)
                  setEditingTaskTitle(task.title)
                }}
                onTaskEditTitleChange={setEditingTaskTitle}
                onTaskEditConfirm={(taskId) => void handleUpdateTask(taskId)}
                onTaskEditCancel={() => {
                  setEditingTaskId(null)
                  setEditingTaskTitle('')
                }}
                onTaskToggle={(task) => void handleToggleTask(task)}
                onTaskDelete={(task) =>
                  setDeleteTarget({
                    kind: 'task',
                    id: task.task_id,
                    label: task.title,
                  })
                }
              />
            )
          })
        )}

        {canEdit && (
          <form className="grid gap-3 rounded-lg border border-[#E9E7EC] bg-white p-4 md:grid-cols-[1fr_auto_auto]" onSubmit={handleSavePlannedActivity}>
            <div className="grid gap-1.5">
              <Label htmlFor="planned-activity-title">{editingActivityId ? 'Editando atividade' : 'Nova atividade do plano'}</Label>
              <Input
                id="planned-activity-title"
                value={activityTitle}
                onChange={(event) => setActivityTitle(event.target.value)}
                placeholder="Ex: Revisar dissertação"
              />
            </div>
            <Button type="submit" size="sm" disabled={isSubmitting || !activityTitle.trim()} className="self-end">
              <Plus className="size-4" />
              {editingActivityId ? 'Salvar' : 'Adicionar atividade'}
            </Button>
            {editingActivityId !== null && (
              <Button
                type="button"
                variant="ghost"
                size="sm"
                className="self-end"
                onClick={() => {
                  setEditingActivityId(null)
                  setActivityTitle('')
                }}
              >
                Cancelar
              </Button>
            )}
          </form>
        )}
      </section>

      <ConfirmDeleteDialog
        target={deleteTarget}
        isSubmitting={isSubmitting}
        onCancel={() => setDeleteTarget(null)}
        onConfirm={() => void handleConfirmDelete()}
      />

    </Root>
  )

  function updatePlannedActivity(index: number, field: string, value: string | number) {
    const nextActivities = studyPlan.planned_activities.map((activity, currentIndex) =>
      currentIndex === index ? { ...activity, [field]: value } : activity,
    )
    setStudyPlan({ ...studyPlan, planned_activities: nextActivities })
  }

  function toggleStage(stageId: string) {
    setOpenStageIds((current) => {
      const nextStageIds = new Set(current)
      if (nextStageIds.has(stageId)) {
        nextStageIds.delete(stageId)
      } else {
        nextStageIds.add(stageId)
      }
      return nextStageIds
    })
  }
}

function StudyPlanInput({
  id,
  label,
  value,
  onChange,
  placeholder,
}: {
  id: string
  label: string
  value: string
  onChange: (value: string) => void
  placeholder?: string
}) {
  return (
    <div className="grid gap-2">
      <Label htmlFor={id}>{label}</Label>
      <Input id={id} value={value} onChange={(event) => onChange(event.target.value)} placeholder={placeholder} />
    </div>
  )
}

function PlannedActivityRow({
  activity,
  index,
  canManage,
  isEditing,
  isSubmitting,
  onChange,
  onEdit,
  onCancelEdit,
  onSaveEdit,
  onRemove,
}: {
  activity: PlannedActivity
  index: number
  canManage: boolean
  isEditing: boolean
  isSubmitting: boolean
  onChange: (index: number, field: string, value: string | number) => void
  onEdit: () => void
  onCancelEdit: () => void
  onSaveEdit: () => void
  onRemove: () => void
}) {
  return (
    <div className="flex min-h-12 items-center justify-between gap-3 rounded-lg border border-[#B9E9B7] bg-[#F8FFF6] px-3.5 py-2 text-sm">
      <div className="flex min-w-0 flex-1 items-center gap-2.5">
        <ChevronDown className="-rotate-90 size-4 shrink-0 text-[#44474F]" />
        <Badge variant="neutral">Disciplina obrigatória</Badge>
        {isEditing ? (
          <div className="grid min-w-0 flex-1 gap-2 md:grid-cols-[1fr_88px_120px]">
            <Input
              autoFocus
              value={activity.name}
              onChange={(event) => onChange(index, 'name', event.target.value)}
              aria-label="Nome da disciplina/componente"
            />
            <Input
              type="number"
              min="0"
              value={activity.credits}
              onChange={(event) => onChange(index, 'credits', Number(event.target.value))}
              aria-label="Créditos"
            />
            <Input
              value={activity.expected_semester}
              onChange={(event) => onChange(index, 'expected_semester', event.target.value)}
              aria-label="Semestre previsto"
            />
          </div>
        ) : (
          <>
            <span className="truncate font-medium text-[#1B1B1F]">{activity.name || 'Disciplina sem nome'}</span>
            <span className="hidden text-xs text-[#44474F] sm:inline">{activity.credits} cr.</span>
            <span className="hidden text-xs text-[#44474F] sm:inline">{activity.expected_semester || '-'}</span>
            <Badge variant="success">Concluída</Badge>
          </>
        )}
      </div>
      {canManage && (
        <div className="flex shrink-0 items-center gap-2">
          {isEditing ? (
            <>
              <Button
                type="button"
                variant="default"
                size="icon-sm"
                aria-label="Salvar disciplina/componente"
                onClick={onSaveEdit}
                disabled={isSubmitting}
              >
                <CheckCircle2 className="size-4" />
              </Button>
              <Button
                type="button"
                variant="ghost"
                size="icon-sm"
                aria-label="Cancelar edição"
                onClick={onCancelEdit}
                disabled={isSubmitting}
              >
                <XCircle className="size-4" />
              </Button>
            </>
          ) : (
            <>
              <Button type="button" variant="ghost" size="icon-sm" aria-label="Editar disciplina/componente" onClick={onEdit} disabled={isSubmitting}>
                <Edit2 className="size-4" />
              </Button>
              <Button type="button" variant="ghost" size="icon-sm" aria-label="Remover disciplina/componente" onClick={onRemove} disabled={isSubmitting}>
                <Trash2 className="size-4" />
              </Button>
            </>
          )}
        </div>
      )}
    </div>
  )
}

function StageRow({
  stage,
  tasks,
  completedCount,
  completionStatus,
  enrollment,
  canEdit,
  canToggleTask,
  isSubmitting,
  isOpen,
  onToggle,
  onEdit,
  onAddTask,
  onDelete,
  addingTaskStageId,
  editingTaskId,
  editingTaskTitle,
  taskDraft,
  onTaskDraftChange,
  onAddTaskConfirm,
  onAddTaskCancel,
  onTaskEditStart,
  onTaskEditTitleChange,
  onTaskEditConfirm,
  onTaskEditCancel,
  onTaskToggle,
  onTaskDelete,
}: {
  stage: Stage
  tasks: Task[]
  completedCount: number
  completionStatus: StageCompletion['status']
  enrollment: string
  canEdit: boolean
  canToggleTask: boolean
  isSubmitting: boolean
  isOpen: boolean
  onToggle: () => void
  onEdit: () => void
  onAddTask: () => void
  onDelete: () => void
  addingTaskStageId: string | null
  editingTaskId: string | null
  editingTaskTitle: string
  taskDraft: string
  onTaskDraftChange: (title: string) => void
  onAddTaskConfirm: () => void
  onAddTaskCancel: () => void
  onTaskEditStart: (task: Task) => void
  onTaskEditTitleChange: (title: string) => void
  onTaskEditConfirm: (taskId: string) => void
  onTaskEditCancel: () => void
  onTaskToggle: (task: Task) => void
  onTaskDelete: (task: Task) => void
}) {
  return (
    <div className="overflow-hidden rounded-lg border border-[#E9E7EC] bg-white text-sm">
      <div className="flex min-h-12 items-center justify-between gap-3 px-3.5 py-2 hover:bg-[#FAF8FD]">
        <button type="button" className="flex min-w-0 flex-1 items-center gap-2.5 text-left" onClick={onToggle}>
          <ChevronDown className={`size-4 shrink-0 text-[#44474F] transition-transform ${isOpen ? '' : '-rotate-90'}`} />
          <Badge variant="neutral">Marco acadêmico</Badge>
          <span className="truncate font-medium text-[#1B1B1F]">{stage.title}</span>
        </button>
        <div className="flex shrink-0 items-center gap-2">
          <span className="hidden text-xs text-[#44474F] sm:inline">
            {completedCount}/{tasks.length}
          </span>
          <Badge variant={STAGE_COMPLETION_VARIANTS[completionStatus]}>{STAGE_COMPLETION_LABELS[completionStatus]}</Badge>
          {canEdit && (
            <>
              <Button type="button" variant="ghost" size="icon-sm" aria-label="Adicionar tarefa" onClick={onAddTask} disabled={isSubmitting}>
                <Plus className="size-4" />
              </Button>
              <Button type="button" variant="ghost" size="icon-sm" aria-label="Editar etapa" onClick={onEdit} disabled={isSubmitting}>
                <Edit2 className="size-4" />
              </Button>
              <Button type="button" variant="ghost" size="icon-sm" aria-label="Excluir etapa" onClick={onDelete} disabled={isSubmitting}>
                <Trash2 className="size-4" />
              </Button>
            </>
          )}
        </div>
      </div>
      {isOpen && (
        <div className="border-t border-[#E9E7EC]">
          {tasks.length === 0 ? (
            <p className="px-7 py-3 text-xs text-[#44474F]">Nenhuma tarefa cadastrada.</p>
          ) : (
            tasks.map((task) => (
              <TaskRow
                key={task.task_id}
                task={task}
                stageId={stage.stage_id}
                enrollment={enrollment}
                canEdit={canEdit}
                isSubmitting={isSubmitting}
                isEditing={editingTaskId === task.task_id}
                editingTitle={editingTaskTitle}
                canToggle={canToggleTask}
                onEditStart={onTaskEditStart}
                onEditTitleChange={onTaskEditTitleChange}
                onEditConfirm={onTaskEditConfirm}
                onEditCancel={onTaskEditCancel}
                onToggle={onTaskToggle}
                onDelete={onTaskDelete}
              />
            ))
          )}
          {canEdit && addingTaskStageId === stage.stage_id && (
            <div className="flex items-center gap-2 border-t border-[#F5F3F7] bg-[#F5F3F7] px-7 py-2.5">
              <Input
                autoFocus
                value={taskDraft}
                onChange={(event) => onTaskDraftChange(event.target.value)}
                placeholder="Nome da nova tarefa"
                onKeyDown={(event) => {
                  if (event.key === 'Enter') {
                    event.preventDefault()
                    onAddTaskConfirm()
                  }
                }}
              />
              <Button type="button" variant="default" size="icon-sm" aria-label="Salvar tarefa" onClick={onAddTaskConfirm} disabled={isSubmitting}>
                <Plus className="size-4" />
              </Button>
              <Button type="button" variant="ghost" size="icon-sm" aria-label="Cancelar" onClick={onAddTaskCancel} disabled={isSubmitting}>
                <XCircle className="size-4" />
              </Button>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function TaskRow({
  task,
  stageId,
  enrollment,
  canEdit,
  canToggle,
  isSubmitting,
  isEditing,
  editingTitle,
  onEditStart,
  onEditTitleChange,
  onEditConfirm,
  onEditCancel,
  onToggle,
  onDelete,
}: {
  task: Task
  stageId: string
  enrollment: string
  canEdit: boolean
  canToggle: boolean
  isSubmitting: boolean
  isEditing: boolean
  editingTitle: string
  onEditStart: (task: Task) => void
  onEditTitleChange: (title: string) => void
  onEditConfirm: (taskId: string) => void
  onEditCancel: () => void
  onToggle: (task: Task) => void
  onDelete: (task: Task) => void
}) {
  const status = taskStatus(task.status)
  const isChecked = task.status !== 'pending'
  const canChange = canToggle && (canEdit ? task.status !== 'pending' : task.status === 'pending')
  return (
    <div className="flex items-center justify-between gap-3 border-b border-[#F5F3F7] px-7 py-2.5 last:border-0 hover:bg-[#FAF8FD]">
      <div className="flex min-w-0 items-center gap-2.5">
        <input
          type="checkbox"
          checked={isChecked}
          disabled={!canChange || isSubmitting}
          aria-label={isChecked ? 'Reabrir tarefa' : 'Concluir tarefa'}
          onChange={() => onToggle(task)}
          className="size-4 shrink-0 rounded border-[#C5C6D0] accent-[#315CAA] disabled:cursor-not-allowed disabled:opacity-50"
        />
        {isEditing ? (
          <Input
            autoFocus
            value={editingTitle}
            onChange={(event) => onEditTitleChange(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter') {
                event.preventDefault()
                onEditConfirm(task.task_id)
              }
            }}
          />
        ) : (
          <span className="truncate text-sm text-[#1B1B1F]">{task.title}</span>
        )}
      </div>
      <div className="flex shrink-0 items-center gap-2">
        <Badge variant={status.variant}>{status.label}</Badge>
        {canEdit && isEditing ? (
          <>
            <Button type="button" variant="default" size="icon-sm" aria-label="Salvar tarefa" onClick={() => onEditConfirm(task.task_id)} disabled={isSubmitting}>
              <CheckCircle2 className="size-4" />
            </Button>
            <Button type="button" variant="ghost" size="icon-sm" aria-label="Cancelar edição" onClick={onEditCancel} disabled={isSubmitting}>
              <XCircle className="size-4" />
            </Button>
          </>
        ) : (
          <>
            <Button asChild variant="ghost" size="icon-sm" aria-label="Detalhes da tarefa">
              <Link to={`/students/${enrollment}/work-plan/activities/${stageId}`}>
                <ChevronDown className="-rotate-90 size-4" />
              </Link>
            </Button>
            {canEdit && (
              <>
                <Button type="button" variant="ghost" size="icon-sm" aria-label="Editar tarefa" onClick={() => onEditStart(task)} disabled={isSubmitting}>
                  <Edit2 className="size-4" />
                </Button>
                <Button type="button" variant="ghost" size="icon-sm" aria-label="Remover tarefa" onClick={() => onDelete(task)} disabled={isSubmitting}>
                  <Trash2 className="size-4" />
                </Button>
              </>
            )}
          </>
        )}
      </div>
    </div>
  )
}

function ConfirmDeleteDialog({
  target,
  isSubmitting,
  onCancel,
  onConfirm,
}: {
  target: DeleteTarget | null
  isSubmitting: boolean
  onCancel: () => void
  onConfirm: () => void
}) {
  return (
    <Dialog open={target !== null} onOpenChange={(open) => !open && onCancel()}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Confirmar exclusão</DialogTitle>
          <DialogDescription>
            Tem certeza que deseja excluir "{target?.label}"? Essa ação não pode ser desfeita.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <Button type="button" variant="ghost" onClick={onCancel} disabled={isSubmitting}>
            Cancelar
          </Button>
          <Button type="button" variant="destructive" onClick={onConfirm} disabled={isSubmitting}>
            {isSubmitting && <Loader2 className="size-4 animate-spin" />}
            Excluir
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

function taskStatus(status: Task['status']): { label: string; variant: 'neutral' | 'warning' | 'success' } {
  if (status === 'closed') {
    return { label: 'Concluída', variant: 'success' }
  }
  if (status === 'reported_done') {
    return { label: 'Aguardando revisão', variant: 'warning' }
  }
  return { label: 'Pendente', variant: 'neutral' }
}

function StudyPlanTextarea({
  id,
  label,
  value,
  onChange,
  placeholder,
}: {
  id: string
  label: string
  value: string
  onChange: (value: string) => void
  placeholder?: string
}) {
  return (
    <div className="grid gap-2">
      <Label htmlFor={id}>{label}</Label>
      <Textarea id={id} value={value} onChange={(event) => onChange(event.target.value)} placeholder={placeholder} />
    </div>
  )
}

function StudyPlanSummary({ studyPlan, action }: { studyPlan: StudyPlan; action?: ReactNode }) {
  return (
    <Card className="border border-[#E9E7EC] bg-white">
      <CardHeader className="flex flex-row items-start justify-between gap-3 p-4">
        <div>
          <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Dados do plano</CardTitle>
          <CardDescription className="text-xs text-[#44474F]">Resumo baseado no formulário oficial do PPGES.</CardDescription>
        </div>
        {action}
      </CardHeader>
      <CardContent className="space-y-4 p-4 pt-0">
        <div className="grid gap-2 text-sm md:grid-cols-2">
          <p>
            <strong>Curso:</strong> {studyPlan.course_name || '-'}
          </p>
          <p>
            <strong>Linha de pesquisa:</strong> {studyPlan.research_line || '-'}
          </p>
          <p>
            <strong>Semestre de ingresso:</strong> {studyPlan.entry_semester || '-'}
          </p>
          <p>
            <strong>Conclusão prevista:</strong> {studyPlan.expected_completion_semester || '-'}
          </p>
        </div>
        <Table>
          <TableHeader className="bg-secondary-container/70">
            <TableRow>
              <TableHead>Disciplina/atividade</TableHead>
              <TableHead>Créditos</TableHead>
              <TableHead>Semestre previsto</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {studyPlan.planned_activities.map((activity, index) => (
              <TableRow key={`${activity.name}-${index}`}>
                <TableCell>{activity.name || '-'}</TableCell>
                <TableCell>{activity.credits}</TableCell>
                <TableCell>{activity.expected_semester || '-'}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
        <SummaryList title="Eventos e/ou periódicos de interesse" items={studyPlan.target_venues} />
        <div className="space-y-1 text-body-medium">
          <p className="font-medium">Tema provável da pesquisa</p>
          <p className="text-muted-foreground">{studyPlan.research_theme || '-'}</p>
        </div>
      </CardContent>
    </Card>
  )
}

function StatCard({ label, value, color }: { label: string; value: string | number; color: string }) {
  return (
    <Card className="p-4">
      <p className="text-xs text-[#44474F]">{label}</p>
      <p className="mt-1 text-2xl font-bold" style={{ color }}>{value}</p>
    </Card>
  )
}

function SummaryList({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="space-y-1 text-body-medium">
      <p className="font-medium">{title}</p>
      {items.length === 0 ? <p className="text-muted-foreground">-</p> : <ul className="list-disc space-y-1 pl-5 text-muted-foreground">
        {items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>}
    </div>
  )
}

function normalizeStudyPlan(value: Partial<StudyPlan>): StudyPlan {
  const studyPlan = { ...DEFAULT_STUDY_PLAN, ...value }
  const normalizedStudyPlan = {
    ...studyPlan,
    target_venues: Array.isArray(value.target_venues) ? value.target_venues : [],
    planned_activities: Array.isArray(value.planned_activities)
      ? value.planned_activities
      : DEFAULT_STUDY_PLAN.planned_activities,
    other_activities: normalizeOtherActivities(value.other_activities),
  }
  return normalizedStudyPlan
}

function normalizeOtherActivities(value: unknown): { title: string; is_done: boolean }[] {
  if (!Array.isArray(value)) {
    return []
  }

  const activities = value
    .map((item) => {
      if (typeof item === 'string') {
        return { title: item, is_done: false }
      }
      if (typeof item === 'object' && item !== null && 'title' in item) {
        const activity = item as { title?: unknown; is_done?: unknown }
        return { title: String(activity.title || ''), is_done: activity.is_done === true }
      }
      return null
    })
    .filter((item): item is { title: string; is_done: boolean } => item !== null && item.title.trim().length > 0)
  return activities
}

function linesFromText(value: string): string[] {
  const lines = value
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
  return lines
}
