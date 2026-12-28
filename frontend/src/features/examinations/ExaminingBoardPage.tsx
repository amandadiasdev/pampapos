import { useEffect, useState } from 'react'
import { ChevronDown, ChevronUp, CheckCircle2, XCircle } from 'lucide-react'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { confirmBoard, createExaminingBoard, fetchExaminingBoards, rejectBoard, validateBoard } from './examinationService'
import type { BoardMember, ExaminationKind, ExaminingBoard, ReviewStatus } from './examinationTypes'

interface Props {
  enrollment: string
  kind: ExaminationKind
  role: 'advisor' | 'coordinator' | 'student'
  hasCoAdvisor?: boolean
}

const kindLabel: Record<ExaminationKind, string> = {
  qualification: 'Qualificação',
  defense: 'Defesa',
}

const statusLabel: Record<ReviewStatus, string> = {
  draft: 'Rascunho',
  confirmed: 'Confirmada',
  rejected: 'Devolvida',
}

const statusVariant: Record<ReviewStatus, string> = {
  draft: 'bg-secondary text-secondary-foreground',
  confirmed: 'bg-success-bg text-success-foreground',
  rejected: 'bg-destructive/10 text-destructive',
}

const emptyMember = (): BoardMember => ({
  name: '',
  institution: '',
  is_external: false,
  has_doctorate: false,
})

export default function ExaminingBoardPage({ enrollment, kind, role, hasCoAdvisor = false }: Props) {
  const [boards, setBoards] = useState<ExaminingBoard[]>([])
  const [chairAdvisorId, setChairAdvisorId] = useState('')
  const [members, setMembers] = useState<BoardMember[]>([emptyMember()])
  const [showForm, setShowForm] = useState(false)
  const [rejectingId, setRejectingId] = useState<string | null>(null)
  const [rejectReason, setRejectReason] = useState('')
  const [success, setSuccess] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  function clearMessages() {
    setSuccess(null)
    setError(null)
  }

  useEffect(() => {
    let active = true
    fetchExaminingBoards(enrollment, kind)
      .then((items) => {
        if (active) setBoards(items)
      })
      .catch(() => undefined)
    return () => {
      active = false
    }
  }, [enrollment, kind])

  async function load() {
    const items = await fetchExaminingBoards(enrollment, kind)
    setBoards(items)
  }

  function updateMember(index: number, field: keyof BoardMember, value: string | boolean) {
    setMembers((prev) => prev.map((m, i) => (i === index ? { ...m, [field]: value } : m)))
  }

  function addMember() {
    setMembers((prev) => [...prev, emptyMember()])
  }

  function removeMember(index: number) {
    setMembers((prev) => prev.filter((_, i) => i !== index))
  }

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault()
    clearMessages()
    const valid = members.every((m) => m.name.trim() && m.institution.trim())
    if (!valid) {
      setError('Preencha nome e instituição de todos os membros.')
      return
    }
    try {
      await createExaminingBoard(enrollment, kind, {
        chair_advisor_id: chairAdvisorId,
        members,
        has_co_advisor: hasCoAdvisor,
      })
      setSuccess('Banca cadastrada como rascunho. Aguardando confirmação da Coordenação.')
      setChairAdvisorId('')
      setMembers([emptyMember()])
      setShowForm(false)
      void load()
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  async function handleConfirm(boardId: string) {
    clearMessages()
    try {
      const validation = await validateBoard(boardId, kind)
      if (!validation.is_valid) {
        setError(validation.messages.join(' '))
        return
      }
      await confirmBoard(boardId, kind)
      setSuccess('Banca confirmada.')
      void load()
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  async function handleReject(boardId: string) {
    clearMessages()
    if (!rejectReason.trim()) {
      setError('Informe o motivo da devolução.')
      return
    }
    try {
      await rejectBoard(boardId, kind, rejectReason)
      setSuccess('Banca devolvida para correção.')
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
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Banca de {kindLabel[kind].toLowerCase()}</CardTitle>
              <Button variant="outline" size="sm" onClick={() => setShowForm((v) => !v)}>
                {showForm ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                {showForm ? 'Fechar' : 'Nova banca'}
              </Button>
            </div>
          </CardHeader>
          {showForm && (
            <CardContent className="p-4 pt-0">
              <form onSubmit={handleCreate} className="space-y-4">
                <div className="space-y-1">
                  <label className="text-label-medium">ID do orientador presidente</label>
                  <input
                    className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                    value={chairAdvisorId}
                    onChange={(e) => setChairAdvisorId(e.target.value)}
                    placeholder="Ex: prof.dra.ana@unipampa.edu.br"
                    required
                  />
                </div>

                <div className="space-y-2">
                  <p className="text-label-medium">Membros da banca</p>
                  {members.map((member, i) => (
                    <div key={i} className="space-y-2 rounded-md border border-[#E9E7EC] bg-[#FAF8FD] p-3">
                      <div className="flex items-center justify-between">
                        <p className="text-label-small text-muted-foreground">Membro {i + 1}</p>
                        {members.length > 1 && (
                          <button
                            type="button"
                            onClick={() => removeMember(i)}
                            className="text-label-small text-destructive hover:underline"
                          >
                            Remover
                          </button>
                        )}
                      </div>
                      <input
                        className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                        placeholder="Nome completo"
                        value={member.name}
                        onChange={(e) => updateMember(i, 'name', e.target.value)}
                        required
                      />
                      <input
                        className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                        placeholder="Instituição"
                        value={member.institution}
                        onChange={(e) => updateMember(i, 'institution', e.target.value)}
                        required
                      />
                      <div className="flex gap-4">
                        <label className="flex items-center gap-2 text-body-small cursor-pointer">
                          <input
                            type="checkbox"
                            checked={member.has_doctorate}
                            onChange={(e) => updateMember(i, 'has_doctorate', e.target.checked)}
                          />
                          Doutor(a)
                        </label>
                        <label className="flex items-center gap-2 text-body-small cursor-pointer">
                          <input
                            type="checkbox"
                            checked={member.is_external}
                            onChange={(e) => updateMember(i, 'is_external', e.target.checked)}
                          />
                          Externo(a)
                        </label>
                      </div>
                    </div>
                  ))}
                  <Button type="button" variant="outline" size="sm" onClick={addMember}>
                    Adicionar membro
                  </Button>
                </div>

                <Button type="submit">Cadastrar banca</Button>
              </form>
            </CardContent>
          )}
        </Card>
      )}

      <div className="space-y-4">
        <p className="text-sm font-semibold text-[#1B1B1F]">Bancas cadastradas</p>
        {boards.length === 0 && (
          <p className="text-body-medium text-muted-foreground">Nenhuma banca registrada.</p>
        )}
        {boards.map((board) => (
          <Card key={board.examining_board_id} className="border border-[#E9E7EC] bg-white">
            <CardContent className="space-y-2 p-4">
              <div className="flex items-start justify-between gap-4">
                <div className="space-y-1">
                  <p className="text-label-small text-muted-foreground">
                    Presidida por {board.chair_advisor_id}
                  </p>
                  <p className="text-body-small text-muted-foreground">
                    {board.members.length} membro(s) ·{' '}
                    {board.members.filter((m) => m.is_external).length} externo(s) ·{' '}
                    {board.members.filter((m) => m.has_doctorate).length} doutor(es)
                  </p>
                </div>
                <Badge className={statusVariant[board.review_status]}>
                  {statusLabel[board.review_status]}
                </Badge>
              </div>

              {board.review_status === 'rejected' && board.rejection_reason && (
                <p className="text-body-small text-destructive">Motivo: {board.rejection_reason}</p>
              )}

              {role === 'coordinator' && board.review_status === 'draft' && (
                <div className="flex gap-2 pt-2">
                  <Button size="sm" onClick={() => handleConfirm(board.examining_board_id)}>
                    Confirmar
                  </Button>
                  <Button size="sm" variant="outline" onClick={() => setRejectingId(board.examining_board_id)}>
                    Devolver
                  </Button>
                </div>
              )}

              {rejectingId === board.examining_board_id && (
                <div className="space-y-2 pt-2">
                  <input
                    className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                    placeholder="Motivo da devolução"
                    value={rejectReason}
                    onChange={(e) => setRejectReason(e.target.value)}
                  />
                  <div className="flex gap-2">
                    <Button
                      size="sm"
                      variant="destructive"
                      onClick={() => handleReject(board.examining_board_id)}
                    >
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
