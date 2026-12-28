import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link } from 'react-router-dom'

import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

type ForgotPasswordProps = {
  defaultEmail?: string
}

const INSTITUTIONAL_EMAIL_SUFFIX = 'unipampa.edu.br'

function isInstitutionalEmail(value: string): boolean {
  const trimmed = value.trim().toLowerCase()
  const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailPattern.test(trimmed) && trimmed.endsWith(`@${INSTITUTIONAL_EMAIL_SUFFIX}`)
}

export default function ForgotPassword({ defaultEmail = '' }: ForgotPasswordProps) {
  const [email, setEmail] = useState(defaultEmail)
  const [statusMessage, setStatusMessage] = useState<string | null>(null)

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (!isInstitutionalEmail(email)) {
      setStatusMessage('Informe um e-mail institucional válido.')
      return
    }
    setStatusMessage('Enviaremos instruções para recuperação de senha, se este e-mail estiver cadastrado.')
  }

  return (
    <main className="relative min-h-screen bg-[#f5efe6] px-4 py-12">
      <Card className="w-full border border-border/70 bg-white/95">
        <CardHeader className="space-y-4 text-center">
          <CardTitle className="text-title-large text-foreground">Esqueci a senha</CardTitle>
          <CardDescription className="text-body-medium text-muted-foreground">
            Informe seu e-mail institucional para recuperar o acesso.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="recovery-email">E-mail institucional</Label>
              <Input
                id="recovery-email"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder={`nome@${INSTITUTIONAL_EMAIL_SUFFIX}`}
              />
            </div>
            <Button type="submit" className="w-full">
              Enviar instruções
            </Button>
          </form>
          {statusMessage && <p className="text-body-small text-muted-foreground">{statusMessage}</p>}
          <Link to="/login" className="block text-center text-label-medium text-primary underline-offset-2 hover:underline">
            Voltar para login
          </Link>
        </CardContent>
      </Card>
    </main>
  )
}
