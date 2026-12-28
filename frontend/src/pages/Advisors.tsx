import { useEffect, useState } from 'react'
import { CheckCircle2, Edit2, Loader2, UserPlus, XCircle } from 'lucide-react'

import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { createAdvisor, fetchAdvisors, updateAdvisor, type Advisor } from '@/services/advisors'

export default function Advisors() {
  const [advisors, setAdvisors] = useState<Advisor[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isAddAdvisorOpen, setIsAddAdvisorOpen] = useState(false)
  const [editingAdvisor, setEditingAdvisor] = useState<Advisor | null>(null)
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  useEffect(() => {
    let active = true

    async function loadAdvisors() {
      try {
        const loadedAdvisors = await fetchAdvisors()
        if (active) {
          setAdvisors(loadedAdvisors)
        }
      } catch (err: unknown) {
        if (active) {
          setError(err instanceof Error ? err.message : 'Erro ao carregar orientadores.')
        }
      } finally {
        if (active) {
          setIsLoading(false)
        }
      }
    }

    void loadAdvisors()

    return () => {
      active = false
    }
  }, [])

  function resetForm() {
    setName('')
    setEmail('')
    setEditingAdvisor(null)
  }

  function openEditAdvisor(advisor: Advisor) {
    setEditingAdvisor(advisor)
    setName(advisor.name)
    setEmail(advisor.email)
    setIsAddAdvisorOpen(true)
  }

  async function handleSaveAdvisor(event: React.FormEvent) {
    event.preventDefault()
    setError(null)
    setSuccess(null)

    if (!name.trim() || !email.trim()) {
      setError('Preencha nome e e-mail do orientador.')
      return
    }

    setIsSubmitting(true)
    try {
      const advisor = editingAdvisor
        ? await updateAdvisor(editingAdvisor.advisor_id, name.trim(), email.trim())
        : await createAdvisor(name.trim(), email.trim())
      setAdvisors((currentAdvisors) => {
        if (!editingAdvisor) {
          return [...currentAdvisors, advisor]
        }
        return currentAdvisors.map((currentAdvisor) =>
          currentAdvisor.advisor_id === advisor.advisor_id ? advisor : currentAdvisor
        )
      })
      setSuccess(`Orientador "${advisor.name}" salvo com sucesso.`)
      resetForm()
      setIsAddAdvisorOpen(false)
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Erro ao salvar orientador.')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <main className="w-full space-y-4">
      <header className="flex items-center justify-between gap-3">
        <div>
          <h1 className="text-base font-semibold text-[#1B1B1F]">Orientadores</h1>
          <p className="text-xs text-[#44474F]">{advisors.length} orientadores cadastrados.</p>
        </div>
        <Button size="sm" onClick={() => setIsAddAdvisorOpen(true)}>
          <UserPlus className="size-4" />
          Novo orientador
        </Button>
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

      <Card className="border border-[#E9E7EC] bg-white">
        <CardContent className="p-0">
          {isLoading ? (
            <div className="flex h-40 items-center justify-center">
              <Loader2 className="size-8 animate-spin text-primary" />
            </div>
          ) : (
            <Table>
              <TableHeader className="bg-[#FAF8FD]">
                <TableRow>
                  <TableHead>Nome</TableHead>
                  <TableHead>E-mail</TableHead>
                  <TableHead className="w-20 text-right">Ações</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {advisors.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={3} className="py-8 text-center text-muted-foreground">
                      Nenhum orientador cadastrado.
                    </TableCell>
                  </TableRow>
                ) : (
                  advisors.map((advisor) => (
                    <TableRow key={advisor.advisor_id} className="hover:bg-[#FAF8FD]">
                      <TableCell className="text-sm font-medium text-[#1B1B1F]">{advisor.name}</TableCell>
                      <TableCell>{advisor.email}</TableCell>
                      <TableCell className="text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => openEditAdvisor(advisor)}
                          aria-label={`Editar ${advisor.name}`}
                        >
                          <Edit2 className="size-4" />
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <Dialog
        open={isAddAdvisorOpen}
        onOpenChange={(open) => {
          setIsAddAdvisorOpen(open)
          if (!open) {
            resetForm()
          }
        }}
      >
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{editingAdvisor ? 'Editar orientador' : 'Adicionar orientador'}</DialogTitle>
            <DialogDescription>Cadastre o docente para uso nas orientações de discentes.</DialogDescription>
          </DialogHeader>

          <form onSubmit={handleSaveAdvisor}>
            <div className="space-y-4 py-2">
              <div className="grid gap-2">
                <Label htmlFor="advisor-name">Nome</Label>
                <Input
                  id="advisor-name"
                  required
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                  placeholder="Ex: Ada Lovelace"
                />
              </div>

              <div className="grid gap-2">
                <Label htmlFor="advisor-email">E-mail</Label>
                <Input
                  id="advisor-email"
                  required
                  type="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  placeholder="ada@unipampa.edu.br"
                />
              </div>
            </div>

            <DialogFooter>
              <Button variant="ghost" onClick={() => setIsAddAdvisorOpen(false)} type="button">
                Cancelar
              </Button>
              <Button type="submit" disabled={isSubmitting}>
                {isSubmitting && <Loader2 className="mr-2 size-4 animate-spin" />}
                {editingAdvisor ? 'Salvar orientador' : 'Cadastrar orientador'}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </main>
  )
}
