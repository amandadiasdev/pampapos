import { useState } from 'react'
import { Search } from 'lucide-react'

import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { EventChecklist } from '@/features/requirements/EventChecklist'
import { EligibilitySummary } from '@/features/requirements/EligibilitySummary'

export default function DefenseEligibility() {
  const [enrollment, setEnrollment] = useState('')
  const [searchedEnrollment, setSearchedEnrollment] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  async function consult() {
    setErrorMessage(null)
    setIsLoading(true)
    try {
      if (enrollment.trim() === '') {
        throw new Error('Matrícula inválida.');
      }
      setSearchedEnrollment(enrollment.trim())
    } catch (error) {
      setSearchedEnrollment(null)
      setErrorMessage(error instanceof Error ? error.message : 'Não foi possível consultar a aptidão.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <main className="w-full space-y-8 p-6">
      <header className="space-y-2">
        <h1 className="font-heading text-headline-medium">Aptidão à defesa</h1>
        <p className="text-body-medium text-muted-foreground">
          Consulte se o discente cumpre os requisitos necessários para marcar a defesa.
        </p>
      </header>

      {errorMessage && (
        <Alert variant="destructive">
          <AlertDescription>{errorMessage}</AlertDescription>
        </Alert>
      )}

      <Card>
        <CardContent className="p-4">
          <form
            className="flex items-end gap-4"
            onSubmit={(event) => {
              event.preventDefault()
              void consult()
            }}
          >
            <div className="flex-1 space-y-2">
              <Label htmlFor="enrollment">Matrícula</Label>
              <Input
                id="enrollment"
                value={enrollment}
                onChange={(event) => setEnrollment(event.target.value)}
                placeholder="Informe a matrícula do discente"
              />
            </div>
            <Button type="submit" disabled={enrollment.trim() === '' || isLoading} aria-busy={isLoading}>
              <Search size={18} />
              Consultar
            </Button>
          </form>
        </CardContent>
      </Card>

      {searchedEnrollment && (
        <>
          <EligibilitySummary enrollment={searchedEnrollment} event="defense" title="Elegibilidade para Defesa" />
          <EventChecklist enrollment={searchedEnrollment} event="defense" title="Checklist de Defesa" />
        </>
      )}
    </main>
  )
}
