import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link } from 'react-router-dom'

import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  RadioGroup,
  RadioGroupItem,
} from '@/components/ui/radio-group'
import type { UserProfile } from '@/pages/Login'

type FirstAccessData = {
  enrollment: string
  email: string
  password: string
  profile: UserProfile
}

type FirstAccessProps = {
  onSubmit: (payload: FirstAccessData) => void
}

const PROFILE_OPTIONS: Array<{ value: UserProfile; label: string }> = [
  { value: 'student', label: 'Aluno(a)' },
  { value: 'advisor', label: 'Orientador(a)' },
  { value: 'coordinator', label: 'Coordenador(a)' },
]

const INSTITUTIONAL_EMAIL_SUFFIX = 'unipampa.edu.br'

function isInstitutionalEmail(value: string): boolean {
  const trimmed = value.trim().toLowerCase()
  const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailPattern.test(trimmed) && trimmed.endsWith(`@${INSTITUTIONAL_EMAIL_SUFFIX}`)
}

function isValidEnrollment(value: string): boolean {
  const trimmed = value.trim()
  return /^\d{10}$/.test(trimmed)
}

export default function FirstAccess({ onSubmit }: FirstAccessProps) {
  const [profile, setProfile] = useState<UserProfile | null>(null)
  const [enrollment, setEnrollment] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [successMessage, setSuccessMessage] = useState<string | null>(null)

  function handleSubmit(event: FormEvent) {
    event.preventDefault()

    if (!profile) {
      setErrorMessage('Selecione seu perfil para continuar.')
      return
    }

    if (!isValidEnrollment(enrollment)) {
      setErrorMessage('Informe uma matrícula com exatamente 10 dígitos.')
      return
    }

    if (!isInstitutionalEmail(email)) {
      setErrorMessage('Informe um e-mail institucional válido.')
      return
    }

    if (password.length < 6) {
      setErrorMessage('Defina uma senha com pelo menos 6 caracteres.')
      return
    }

    if (password !== confirmPassword) {
      setErrorMessage('A confirmação de senha precisa ser igual à senha.')
      return
    }

    setErrorMessage(null)
    onSubmit({
      enrollment: enrollment.trim(),
      email: email.trim(),
      password: password.trim(),
      profile,
    })
    setSuccessMessage('Conta criada com sucesso. Retorne ao login para entrar.')
  }

  return (
    <main className="relative min-h-screen bg-[#f5efe6] px-4 py-12">
      <Card className="w-full border border-border/70 bg-white/95">
        <CardHeader className="space-y-4 text-center">
          <CardTitle className="text-title-large text-foreground">Primeiro acesso</CardTitle>
          <CardDescription className="text-body-medium text-muted-foreground">
            Informe seus dados institucionais para criar sua conta.
          </CardDescription>
        </CardHeader>

        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="first-profile">Selecione seu perfil</Label>
              <RadioGroup
                id="first-profile"
                value={profile ?? ''}
                onValueChange={(value) => setProfile(value as UserProfile)}
              >
                {PROFILE_OPTIONS.map((option) => (
                  <label key={option.value} className="flex items-center justify-between rounded-lg border border-border p-2">
                    <span className="text-body-medium text-foreground">{option.label}</span>
                    <RadioGroupItem value={option.value} />
                  </label>
                ))}
              </RadioGroup>
            </div>

            <div className="space-y-2">
              <Label htmlFor="first-enrollment">Matrícula</Label>
              <Input
                id="first-enrollment"
                value={enrollment}
                onChange={(event) => setEnrollment(event.target.value)}
                placeholder="Digite sua matrícula"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="first-email">E-mail institucional</Label>
              <Input
                id="first-email"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder={`nome@${INSTITUTIONAL_EMAIL_SUFFIX}`}
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="first-password">Senha</Label>
              <Input
                id="first-password"
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder="Crie uma senha"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="first-confirm-password">Confirmar senha</Label>
              <Input
                id="first-confirm-password"
                type="password"
                value={confirmPassword}
                onChange={(event) => setConfirmPassword(event.target.value)}
                placeholder="Repita a senha"
              />
            </div>

            {errorMessage && <p className="rounded-sm bg-error-container p-3 text-label-small text-error">{errorMessage}</p>}
            {successMessage && (
              <p className="rounded-sm bg-secondary-container p-3 text-label-small text-on-secondary-container">
                {successMessage}
              </p>
            )}

            <Button type="submit" className="w-full">
              Criar conta
            </Button>
          </form>

          <div className="mt-4">
            <Link to="/login" className="text-label-medium text-primary underline-offset-2 hover:underline">
              Já tenho uma conta
            </Link>
          </div>
        </CardContent>
      </Card>
    </main>
  )
}
