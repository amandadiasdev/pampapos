import { useEffect, useState } from 'react'
import { CheckCircle2, XCircle } from 'lucide-react'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { createExaminationResult, fetchDefenseResults, fetchExaminingBoards } from './examinationService'
import type { ExaminationKind, ExaminationResult, ExaminingBoard } from './examinationTypes'

interface Props {
  enrollment: string
  kind: ExaminationKind
  role: 'advisor' | 'coordinator' | 'student'
}

const kindLabel: Record<ExaminationKind, string> = {
  qualification: 'qualificação',
  defense: 'defesa',
}

export default function ExaminationResultPage({ enrollment, kind, role }: Props) {
  const [results, setResults] = useState<ExaminationResult[]>([])
  const [confirmedBoards, setConfirmedBoards] = useState<ExaminingBoard[]>([])
  const [boardId, setBoardId] = useState('')
  const [scheduledDate, setScheduledDate] = useState('')
  const [result, setResult] = useState<'approved' | 'not_approved'>('approved')
  const [success, setSuccess] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  function clearMessages() {
    setSuccess(null)
    setError(null)
  }

  useEffect(() => {
    let active = true
    Promise.all([fetchDefenseResults(enrollment), fetchExaminingBoards(enrollment, kind)])
      .then(([allResults, allBoards]) => {
        if (!active) return
        const matchingBoards = allBoards.filter((board) => board.review_status === 'confirmed')
        setResults(allResults.filter((record) => record.kind === kind))
        setConfirmedBoards(matchingBoards)
        setBoardId('')
      })
      .catch(() => undefined)
    return () => {
      active = false
    }
  }, [enrollment, kind])

  async function load() {
    const [allResults, allBoards] = await Promise.all([fetchDefenseResults(enrollment), fetchExaminingBoards(enrollment, kind)])
    setResults(allResults.filter((record) => record.kind === kind))
    setConfirmedBoards(allBoards.filter((board) => board.review_status === 'confirmed'))
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    clearMessages()
    try {
      await createExaminationResult(enrollment, kind, {
        examining_board_id: boardId,
        scheduled_date: scheduledDate,
        result,
      })
      setSuccess(`Resultado da ${kindLabel[kind]} registrado.`)
      setBoardId('')
      setScheduledDate('')
      setResult('approved')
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

      {role === 'coordinator' && (
        <Card className="border border-[#E9E7EC] bg-white">
          <CardHeader className="p-4">
            <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Registrar resultado da {kindLabel[kind]}</CardTitle>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-1">
                <label className="text-label-medium">Banca examinadora confirmada</label>
                <select
                  className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                  value={boardId}
                  onChange={(e) => setBoardId(e.target.value)}
                  required
                >
                  <option value="">Selecione uma banca confirmada</option>
                  {confirmedBoards.map((board) => (
                    <option key={board.examining_board_id} value={board.examining_board_id}>
                      {board.chair_advisor_id} · {board.members.length} membro(s)
                    </option>
                  ))}
                </select>
                {confirmedBoards.length === 0 && (
                  <p className="text-body-small text-muted-foreground">
                    Nenhuma banca confirmada disponível para este exame.
                  </p>
                )}
              </div>
              <div className="space-y-1">
                <label className="text-label-medium">Data realizada</label>
                <input
                  type="date"
                  className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                  value={scheduledDate}
                  onChange={(e) => setScheduledDate(e.target.value)}
                  required
                />
              </div>
              <div className="space-y-1">
                <label className="text-label-medium">Resultado</label>
                <select
                  className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                  value={result}
                  onChange={(e) => setResult(e.target.value as 'approved' | 'not_approved')}
                >
                  <option value="approved">Aprovada</option>
                  <option value="not_approved">Reprovada</option>
                </select>
              </div>
              <Button type="submit" disabled={!boardId || !scheduledDate}>
                Registrar resultado
              </Button>
            </form>
          </CardContent>
        </Card>
      )}

      <div className="space-y-4">
        <p className="text-sm font-semibold text-[#1B1B1F]">Resultados registrados</p>
        {results.length === 0 && (
          <p className="text-body-medium text-muted-foreground">Nenhum resultado registrado.</p>
        )}
        {results.map((r) => (
          <Card key={r.defense_record_id} className="border border-[#E9E7EC] bg-white">
            <CardContent className="flex items-center justify-between p-4">
              <div className="space-y-1">
                <p className="text-body-medium">Data: {r.scheduled_date}</p>
                <p className="text-body-small text-muted-foreground">Banca: {r.examining_board_id}</p>
              </div>
              <Badge
                className={
                  r.result === 'approved'
                    ? 'bg-success-bg text-success-foreground'
                    : 'bg-destructive/10 text-destructive'
                }
              >
                {r.result === 'approved' ? 'Aprovada' : 'Reprovada'}
              </Badge>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  )
}
