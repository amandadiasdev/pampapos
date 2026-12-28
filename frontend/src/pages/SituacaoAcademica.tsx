import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { CheckCircle2, ChevronRight, Edit2, Loader2, Search, UserPlus, XCircle } from 'lucide-react'

import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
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
import { fetchAdvisors, type Advisor } from '@/services/advisors'
import { changeSituation, createStudent, fetchStudents, type Student } from '@/services/students'

const REGIME_LABELS: Record<string, string> = {
  regular: 'Regular',
  special: 'Especial',
}

const SITUATION_LABELS: Record<string, string> = {
  regular: 'Regular',
  in_extension: 'Em Prorrogação',
  concluded: 'Concluído',
  dismissed: 'Desligado',
}

const SITUATION_BADGES: Record<string, 'success' | 'warning' | 'info' | 'destructive'> = {
  regular: 'success',
  in_extension: 'warning',
  concluded: 'info',
  dismissed: 'destructive',
}

type SituacaoMode = 'register' | 'list'

type AdvisorSituationFilter = 'active' | 'all' | 'concluded' | 'dismissed'

const ACTIVE_SITUATIONS = new Set(['regular', 'in_extension'])

export default function SituacaoAcademica({
  mode = 'list',
  actorRole,
  actorId,
}: {
  mode?: SituacaoMode
  actorRole?: string
  actorId?: string
}) {
  const navigate = useNavigate()
  const isRegisterMode = mode === 'register'
  const [students, setStudents] = useState<Student[]>([])
  const [advisors, setAdvisors] = useState<Advisor[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isUpdating, setIsUpdating] = useState(false)
  const [advisorSituationFilter, setAdvisorSituationFilter] = useState<AdvisorSituationFilter>('active')
  const [isAddStudentOpen, setIsAddStudentOpen] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [editingStudent, setEditingStudent] = useState<Student | null>(null)
  const [newSituation, setNewSituation] = useState('')
  const [form, setForm] = useState({
    enrollment: '',
    name: '',
    regime: 'regular',
    advisorId: '',
    coAdvisorIds: [] as string[],
    specialCourseText: '',
  })
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)
  const showSituationFilters = actorRole === 'advisor' || actorRole === 'coordinator' || actorRole === 'coordination'
  const isAdvisorProfile = actorRole === 'advisor'

  useEffect(() => {
    let active = true

    async function loadData() {
      try {
        const advisorData = await fetchAdvisors()
        const currentAdvisor = resolveAdvisor(advisorData, actorId ?? '')
        const advisorId = isAdvisorProfile ? currentAdvisor?.advisor_id : undefined
        const studentData = isRegisterMode
          ? []
          : await fetchStudents(actorRole, actorId, advisorId, {
              includeConcluded: showSituationFilters,
            })
        if (active) {
          setStudents(studentData)
          setAdvisors(advisorData)
        }
      } catch (caught: unknown) {
        if (active) {
          setError(caught instanceof Error ? caught.message : 'Erro ao carregar dados acadêmicos.')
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
  }, [actorId, actorRole, isAdvisorProfile, isRegisterMode, showSituationFilters])

  const filteredStudents = students.filter((student) => {
    const normalizedSearch = searchQuery.trim().toLowerCase()
    if (!normalizedSearch) {
      return true
    }
    return student.name.toLowerCase().includes(normalizedSearch) || student.enrollment.includes(normalizedSearch)
  })

  const visibleStudents = showSituationFilters
    ? filteredStudents.filter((student) => {
      if (advisorSituationFilter === 'all') {
        return true
      }
      if (advisorSituationFilter === 'active') {
        return ACTIVE_SITUATIONS.has(student.situation)
      }
      return student.situation === advisorSituationFilter
    })
    : filteredStudents

  async function handleRegister(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setSuccess(null)

    const isRegular = form.regime === 'regular'
    const isMissingRequiredField = !form.enrollment.trim() || !form.name.trim() || (isRegular && !form.advisorId)
    if (isMissingRequiredField) {
      setError('Preencha todos os campos obrigatórios.')
      return
    }

    const coAdvisorIds = isRegular
      ? form.coAdvisorIds.filter((coAdvisorId) => coAdvisorId !== form.advisorId)
      : []
    const specialCourseNames = form.specialCourseText
      .split(',')
      .map((courseName) => courseName.trim())
      .filter(Boolean)

    setIsSubmitting(true)
    try {
      const newStudent = await createStudent(
        form.enrollment.trim(),
        form.name.trim(),
        form.regime,
        isRegular ? form.advisorId : '',
        coAdvisorIds,
        isRegular ? [] : specialCourseNames,
      )
      setStudents((current) => [...current, newStudent])
      setSuccess(`Discente "${newStudent.name}" cadastrado com sucesso!`)
      resetRegistrationForm()
      setIsAddStudentOpen(false)
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Erro ao cadastrar discente.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleUpdateSituation() {
    if (!editingStudent || !newSituation) return
    setError(null)
    setSuccess(null)
    setIsUpdating(true)

    try {
      const updatedStudent = await changeSituation(editingStudent.enrollment, newSituation)
      setStudents((current) =>
        current.map((student) => (student.enrollment === updatedStudent.enrollment ? updatedStudent : student))
      )
      setSuccess(`Situação de "${updatedStudent.name}" atualizada para "${SITUATION_LABELS[newSituation]}".`)
      setEditingStudent(null)
      setNewSituation('')
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Erro ao atualizar situação.')
    } finally {
      setIsUpdating(false)
    }
  }

  function advisorName(advisorId: string): string {
    const advisor = advisors.find((candidate) => candidate.advisor_id === advisorId)
    return advisor?.name ?? advisorId
  }

  function resetRegistrationForm() {
    setForm({
      enrollment: '',
      name: '',
      regime: 'regular',
      advisorId: '',
      coAdvisorIds: [],
      specialCourseText: '',
    })
  }

  function toggleCoAdvisor(coAdvisorId: string, checked: boolean) {
    setForm((current) => ({
      ...current,
      coAdvisorIds: checked
        ? [...current.coAdvisorIds.filter((advisor) => advisor !== coAdvisorId), coAdvisorId]
        : current.coAdvisorIds.filter((advisor) => advisor !== coAdvisorId),
    }))
  }

  return (
    <main className="w-full space-y-4">
      <header className="flex items-center justify-between gap-3">
        <div>
          <h1 className="text-base font-semibold text-[#1B1B1F]">{isRegisterMode ? 'Cadastrar discente' : 'Discentes'}</h1>
          <p className="text-xs text-[#44474F]">
            {isRegisterMode ? 'Adicione um novo discente ao programa acadêmico.' : `${visibleStudents.length} discentes encontrados.`}
          </p>
        </div>
        {!isRegisterMode && !isAdvisorProfile && (
          <Button size="sm" onClick={() => setIsAddStudentOpen(true)}>
            <UserPlus className="size-4 mr-2" />
            Novo discente
          </Button>
        )}
      </header>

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

      {isRegisterMode ? (
        <StudentForm
          advisors={advisors}
          form={form}
          isSubmitting={isSubmitting}
          onChange={setForm}
          onSubmit={handleRegister}
          onToggleCoAdvisor={toggleCoAdvisor}
        />
      ) : (
        showSituationFilters ? (
          <div className="space-y-3">
            <Card className="border border-[#E9E7EC] bg-white p-3">
              <div className="flex flex-wrap gap-2">
                <div className="relative min-w-48 flex-1">
                  <Search size={14} className="absolute left-2.5 top-2.5 text-[#44474F]" />
                  <Input
                    value={searchQuery}
                    onChange={(event) => setSearchQuery(event.target.value)}
                    className="h-9 pl-8 text-sm"
                    placeholder="Buscar por nome ou matrícula..."
                  />
                </div>
                <Button
                  type="button"
                  variant={advisorSituationFilter === 'active' ? 'default' : 'outline'}
                  onClick={() => setAdvisorSituationFilter('active')}
                >
                  Ativos
                </Button>
                <Button
                  type="button"
                  variant={advisorSituationFilter === 'concluded' ? 'default' : 'outline'}
                  onClick={() => setAdvisorSituationFilter('concluded')}
                >
                  Concluídos
                </Button>
                <Button
                  type="button"
                  variant={advisorSituationFilter === 'dismissed' ? 'default' : 'outline'}
                  onClick={() => setAdvisorSituationFilter('dismissed')}
                >
                  Desligados
                </Button>
                <Button
                  type="button"
                  variant={advisorSituationFilter === 'all' ? 'default' : 'outline'}
                  onClick={() => setAdvisorSituationFilter('all')}
                >
                  Todos
                </Button>
              </div>
            </Card>
            {isAdvisorProfile ? (
              <AdvisorStudentWorkPlans
                students={visibleStudents}
                isLoading={isLoading}
              />
            ) : (
              <StudentTable
                students={visibleStudents}
                advisors={advisors}
                isLoading={isLoading}
                advisorName={advisorName}
                onOpenStudent={(student) => navigate(`/students/${student.enrollment}/details`)}
                onEditSituation={(student) => {
                  setEditingStudent(student)
                  setNewSituation(student.situation)
                }}
              />
            )}
          </div>
        ) : (
          <div className="space-y-3">
            <Card className="border border-[#E9E7EC] bg-white p-3">
              <div className="relative">
                <Search size={14} className="absolute left-2.5 top-2.5 text-[#44474F]" />
                <Input
                  value={searchQuery}
                  onChange={(event) => setSearchQuery(event.target.value)}
                  className="h-9 pl-8 text-sm"
                  placeholder="Buscar por nome ou matrícula..."
                />
              </div>
            </Card>
            <StudentTable
              students={visibleStudents}
              advisors={advisors}
              isLoading={isLoading}
              advisorName={advisorName}
              onOpenStudent={(student) => navigate(`/students/${student.enrollment}/details`)}
              onEditSituation={(student) => {
                setEditingStudent(student)
                setNewSituation(student.situation)
              }}
            />
          </div>
        )
      )}

      <Dialog
        open={isAddStudentOpen}
        onOpenChange={(open) => {
          setIsAddStudentOpen(open)
          if (!open) resetRegistrationForm()
        }}
      >
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Adicionar novo discente</DialogTitle>
            <DialogDescription>Cadastre um novo discente no programa acadêmico.</DialogDescription>
          </DialogHeader>
          <StudentFormFields
            advisors={advisors}
            form={form}
            onChange={setForm}
            onToggleCoAdvisor={toggleCoAdvisor}
          />
          <DialogFooter>
            <Button variant="ghost" onClick={() => setIsAddStudentOpen(false)} type="button">
              Cancelar
            </Button>
            <Button onClick={(event) => void handleRegister(event)} disabled={isSubmitting}>
              {isSubmitting && <Loader2 className="mr-2 size-4 animate-spin" />}
              Cadastrar Discente
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {!isRegisterMode && (
        <Dialog
          open={editingStudent !== null}
          onOpenChange={(open) => {
            if (!open) {
              setEditingStudent(null)
              setNewSituation('')
            }
          }}
        >
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Alterar Situação Acadêmica</DialogTitle>
              <DialogDescription>
                Atualize a situação oficial do discente {editingStudent?.name} ({editingStudent?.enrollment}).
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div className="grid gap-2">
                <Label htmlFor="situation-select">Nova Situação</Label>
                <Select value={newSituation} onValueChange={setNewSituation}>
                  <SelectTrigger id="situation-select">
                    <SelectValue placeholder="Selecione a situação" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="regular">Regular</SelectItem>
                    {editingStudent?.regime === 'regular' && (
                      <SelectItem value="in_extension">Em Prorrogação</SelectItem>
                    )}
                    <SelectItem value="concluded">Concluído</SelectItem>
                    <SelectItem value="dismissed">Desligado</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            <DialogFooter>
              <Button variant="ghost" onClick={() => setEditingStudent(null)}>
                Cancelar
              </Button>
              <Button onClick={handleUpdateSituation} disabled={isUpdating || !newSituation}>
                {isUpdating && <Loader2 className="mr-2 size-4 animate-spin" />}
                Confirmar Alteração
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}
    </main>
  )
}

function AdvisorStudentWorkPlans({
  students,
  isLoading,
}: {
  students: Student[]
  isLoading: boolean
}) {
  if (isLoading) {
    return (
      <Card>
        <CardContent className="flex h-48 items-center justify-center">
          <Loader2 className="size-8 animate-spin text-primary" />
        </CardContent>
      </Card>
    )
  }

  if (students.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Orientandos</CardTitle>
          <CardDescription>Nenhum discente vinculado ao seu perfil de orientador.</CardDescription>
        </CardHeader>
      </Card>
    )
  }

  return (
    <Card className="border border-[#E9E7EC] bg-white">
      <CardHeader className="p-4">
        <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Orientandos</CardTitle>
        <CardDescription className="text-xs text-[#44474F]">Clique em um orientando para abrir plano, marcos, atividades e pendências.</CardDescription>
      </CardHeader>
      <CardContent className="p-0">
        <Table>
          <TableHeader className="bg-[#FAF8FD]">
            <TableRow>
              <TableHead>Nome</TableHead>
              <TableHead>Matrícula</TableHead>
              <TableHead>Situação</TableHead>
            </TableRow>
          </TableHeader>
        <TableBody>
            {students.map((student) => (
              <TableRow key={student.enrollment}>
                <TableCell>
                  <Link
                    to={`/orientandos/${student.enrollment}`}
                    className="font-medium text-primary transition hover:text-primary/80 hover:underline"
                  >
                    {student.name}
                  </Link>
                </TableCell>
                <TableCell className="font-mono text-body-medium">{student.enrollment}</TableCell>
                <TableCell>
                  <Badge variant={SITUATION_BADGES[student.situation] ?? 'default'}>
                    {SITUATION_LABELS[student.situation] ?? student.situation}
                  </Badge>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  )
}

function resolveAdvisor(advisors: Advisor[], actorId: string): Advisor | undefined {
  const normalizedActorId = actorId.trim().toLowerCase()
  const advisor =
    advisors.find((candidate) => candidate.email.toLowerCase() === normalizedActorId) ??
    advisors.find((candidate) => candidate.advisor_id === actorId) ??
    advisors[0]
  return advisor
}

function StudentForm({
  advisors,
  form,
  isSubmitting,
  onChange,
  onSubmit,
  onToggleCoAdvisor,
}: {
  advisors: Advisor[]
  form: StudentFormState
  isSubmitting: boolean
  onChange: (form: StudentFormState) => void
  onSubmit: (event: FormEvent) => void
  onToggleCoAdvisor: (coAdvisorId: string, checked: boolean) => void
}) {
  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="text-title-medium flex items-center gap-2">
          <UserPlus className="size-5" />
          Cadastrar Discente
        </CardTitle>
        <CardDescription>Adicione um discente ao programa acadêmico.</CardDescription>
      </CardHeader>
      <form onSubmit={onSubmit}>
        <CardContent className="space-y-4">
          <StudentFormFields
            advisors={advisors}
            form={form}
            onChange={onChange}
            onToggleCoAdvisor={onToggleCoAdvisor}
          />
          <Button type="submit" className="w-full" disabled={isSubmitting}>
            {isSubmitting && <Loader2 className="mr-2 size-4 animate-spin" />}
            Cadastrar Discente
          </Button>
        </CardContent>
      </form>
    </Card>
  )
}

type StudentFormState = {
  enrollment: string
  name: string
  regime: string
  advisorId: string
  coAdvisorIds: string[]
  specialCourseText: string
}

function StudentFormFields({
  advisors,
  form,
  onChange,
  onToggleCoAdvisor,
}: {
  advisors: Advisor[]
  form: StudentFormState
  onChange: (form: StudentFormState) => void
  onToggleCoAdvisor: (coAdvisorId: string, checked: boolean) => void
}) {
  return (
    <div className="space-y-4 py-2">
      <div className="grid gap-2">
        <Label htmlFor="enrollment">Matrícula</Label>
        <Input
          id="enrollment"
          required
          value={form.enrollment}
          onChange={(event) => onChange({ ...form, enrollment: event.target.value })}
          placeholder="Ex: 2026000001"
        />
      </div>
      <div className="grid gap-2">
        <Label htmlFor="name">Nome Completo</Label>
        <Input
          id="name"
          required
          value={form.name}
          onChange={(event) => onChange({ ...form, name: event.target.value })}
          placeholder="Ex: Tauani Souza"
        />
      </div>
      <div className="grid gap-2">
        <Label htmlFor="regime">Regime de Admissão</Label>
        <Select value={form.regime} onValueChange={(regime) => onChange({ ...form, regime, advisorId: '', coAdvisorIds: [] })}>
          <SelectTrigger id="regime">
            <SelectValue placeholder="Selecione o regime" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="regular">Regular</SelectItem>
            <SelectItem value="special">Especial</SelectItem>
          </SelectContent>
        </Select>
      </div>
      {form.regime === 'regular' ? (
        <>
          <AdvisorSelect advisors={advisors} form={form} onChange={onChange} />
          <CoAdvisorList advisors={advisors} form={form} onToggle={onToggleCoAdvisor} />
        </>
      ) : (
        <div className="grid gap-2">
          <Label htmlFor="special-courses">Disciplinas isoladas</Label>
          <Input
            id="special-courses"
            value={form.specialCourseText}
            onChange={(event) => onChange({ ...form, specialCourseText: event.target.value })}
            placeholder="Separe as disciplinas por vírgula"
          />
        </div>
      )}
    </div>
  )
}

function AdvisorSelect({
  advisors,
  form,
  onChange,
}: {
  advisors: Advisor[]
  form: StudentFormState
  onChange: (form: StudentFormState) => void
}) {
  return (
    <div className="grid gap-2">
      <Label htmlFor="advisor">Orientador principal</Label>
      <Select value={form.advisorId} onValueChange={(advisorId) => onChange({ ...form, advisorId })}>
        <SelectTrigger id="advisor">
          <SelectValue placeholder="Selecione o orientador" />
        </SelectTrigger>
        <SelectContent>
          {advisors.map((advisor) => (
            <SelectItem key={advisor.advisor_id} value={advisor.advisor_id}>
              {advisor.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  )
}

function CoAdvisorList({
  advisors,
  form,
  onToggle,
}: {
  advisors: Advisor[]
  form: StudentFormState
  onToggle: (coAdvisorId: string, checked: boolean) => void
}) {
  const availableAdvisors = advisors.filter((advisor) => advisor.advisor_id !== form.advisorId)
  return (
    <div className="grid gap-3">
      <Label>Coorientador(a)</Label>
      {availableAdvisors.length === 0 ? (
        <p className="text-body-small text-muted-foreground">-</p>
      ) : (
        availableAdvisors.map((advisor) => (
          <label key={advisor.advisor_id} className="flex items-center gap-2 text-body-medium">
            <Checkbox
              checked={form.coAdvisorIds.includes(advisor.advisor_id)}
              onCheckedChange={(checked) => onToggle(advisor.advisor_id, checked === true)}
            />
            {advisor.name}
          </label>
        ))
      )}
    </div>
  )
}

function StudentTable({
  students,
  advisors,
  isLoading,
  advisorName,
  onOpenStudent,
  onEditSituation,
}: {
  students: Student[]
  advisors: Advisor[]
  isLoading: boolean
  advisorName: (advisorId: string) => string
  onOpenStudent: (student: Student) => void
  onEditSituation: (student: Student) => void
}) {
  return (
    <Card className="border border-[#E9E7EC] bg-white">
      <CardContent className="p-0">
        {isLoading ? (
          <div className="flex h-48 items-center justify-center">
            <Loader2 className="size-8 animate-spin text-primary" />
          </div>
        ) : (
          <Table>
            <TableHeader className="bg-[#FAF8FD]">
              <TableRow>
                <TableHead>Matrícula</TableHead>
                <TableHead>Nome</TableHead>
                <TableHead>Orientador</TableHead>
                <TableHead>Coorientador(a)</TableHead>
                <TableHead>Regime</TableHead>
                <TableHead>Situação</TableHead>
                <TableHead className="w-28 text-right"></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {students.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center text-muted-foreground py-8">
                    Nenhum discente cadastrado no sistema.
                  </TableCell>
                </TableRow>
              ) : (
                students.map((student) => (
                  <TableRow
                    key={student.enrollment}
                    className="cursor-pointer hover:bg-[#FAF8FD]"
                    onClick={() => onOpenStudent(student)}
                  >
                    <TableCell className="font-mono text-xs text-[#44474F]">{student.enrollment}</TableCell>
                    <TableCell className="text-sm font-medium text-[#1B1B1F]">{student.name}</TableCell>
                    <TableCell>{student.advisor_id ? advisorName(student.advisor_id) : '-'}</TableCell>
                    <TableCell>{formatCoAdvisors(student, advisors, advisorName)}</TableCell>
                    <TableCell>{REGIME_LABELS[student.regime] ?? student.regime}</TableCell>
                    <TableCell>
                      <Badge variant={SITUATION_BADGES[student.situation] ?? 'default'}>
                        {SITUATION_LABELS[student.situation] ?? student.situation}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={(event) => {
                          event.stopPropagation()
                          onEditSituation(student)
                        }}
                      >
                        <Edit2 className="size-4" />
                      </Button>
                      <ChevronRight className="ml-1 inline size-4 text-[#C5C6D0]" />
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        )}
      </CardContent>
    </Card>
  )
}

function formatCoAdvisors(student: Student, advisors: Advisor[], advisorName: (advisorId: string) => string): string {
  void advisors
  if (student.co_advisor_ids.length === 0) {
    return '-'
  }
  return student.co_advisor_ids.map((coAdvisorId) => advisorName(coAdvisorId)).join(', ')
}
