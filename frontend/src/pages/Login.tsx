import type { FormEvent } from 'react'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Eye, EyeOff, GraduationCap, ShieldCheck, Users2 } from 'lucide-react'

import logoPampapos from '@/assets/logo-1-clara.png'

export type UserProfile = 'student' | 'advisor' | 'coordinator'

export type LoginData = {
  email: string
  password: string
  profile: UserProfile
}

type LoginProps = {
  onSubmit: (session: LoginData) => void
}

const PROFILE_OPTIONS = [
  {
    value: 'coordinator',
    label: 'Coordenação',
    description: 'Gestão do programa',
    icon: ShieldCheck,
  },
  {
    value: 'advisor',
    label: 'Orientador(a)',
    description: 'Acompanhar orientandos',
    icon: Users2,
  },
  {
    value: 'student',
    label: 'Aluno(a)',
    description: 'Minha situação acadêmica',
    icon: GraduationCap,
  },
] as const

const INSTITUTIONAL_EMAIL_SUFFIX = 'unipampa.edu.br'

function GoogleIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
      <path d="M17.64 9.2c0-.637-.057-1.251-.164-1.84H9v3.481h4.844a4.14 4.14 0 0 1-1.796 2.716v2.259h2.908c1.702-1.567 2.684-3.875 2.684-6.615z" fill="#4285F4" />
      <path d="M9 18c2.43 0 4.467-.806 5.956-2.18l-2.908-2.259c-.806.54-1.837.86-3.048.86-2.344 0-4.328-1.584-5.036-3.711H.957v2.332A8.997 8.997 0 0 0 9 18z" fill="#34A853" />
      <path d="M3.964 10.71A5.41 5.41 0 0 1 3.682 9c0-.593.102-1.17.282-1.71V4.958H.957A8.996 8.996 0 0 0 0 9c0 1.452.348 2.827.957 4.042l3.007-2.332z" fill="#FBBC05" />
      <path d="M9 3.58c1.321 0 2.508.454 3.44 1.345l2.582-2.58C13.463.891 11.426 0 9 0A8.997 8.997 0 0 0 .957 4.958L3.964 7.29C4.672 5.163 6.656 3.58 9 3.58z" fill="#EA4335" />
    </svg>
  )
}

function LoginBackground() {
  return (
    <div className="pointer-events-none absolute inset-0 overflow-hidden">
      <div className="absolute bottom-0 left-0 h-40 w-40 bg-[#315CAA]/30" style={{ clipPath: 'polygon(0 100%, 100% 100%, 0 0)' }} />
      <div className="absolute bottom-0 left-0 h-24 w-24 bg-[#E1730A]/35" style={{ clipPath: 'polygon(0 100%, 100% 100%, 0 0)' }} />
      <div className="absolute right-0 top-0 h-40 w-40 bg-[#315CAA]/30" style={{ clipPath: 'polygon(100% 0, 100% 100%, 0 0)' }} />
      <div className="absolute right-0 top-0 h-24 w-24 bg-[#E1730A]/35" style={{ clipPath: 'polygon(100% 0, 100% 100%, 0 0)' }} />
      <div className="absolute left-8 top-[55%] h-6 w-6 rotate-45 bg-[#E1730A]/55" />
      <div className="absolute right-10 bottom-[42%] h-7 w-7 rotate-45 bg-[#315CAA]/55" />
      <div className="absolute left-14 top-[18%] h-7 w-8 bg-[#315CAA]/50" style={{ clipPath: 'polygon(50% 0, 100% 100%, 0 100%)' }} />
      <div className="absolute right-16 bottom-[22%] h-7 w-8 bg-[#E1730A]/50" style={{ clipPath: 'polygon(50% 0, 100% 100%, 0 100%)' }} />
    </div>
  )
}

function isInstitutionalEmail(value: string): boolean {
  const trimmed = value.trim().toLowerCase()
  const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailPattern.test(trimmed) && trimmed.endsWith(`@${INSTITUTIONAL_EMAIL_SUFFIX}`)
}

export default function Login({ onSubmit }: LoginProps) {
  const [profile, setProfile] = useState<UserProfile | null>(null)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  function handleSubmit(event: FormEvent) {
    event.preventDefault()

    if (!profile) {
      setErrorMessage('Selecione seu perfil antes de entrar.')
      return
    }

    if (!isInstitutionalEmail(email)) {
      setErrorMessage('Informe um e-mail institucional válido.')
      return
    }

    if (!password.trim()) {
      setErrorMessage('Informe a senha para entrar.')
      return
    }

    setErrorMessage(null)
    onSubmit({
      email: email.trim(),
      password: password.trim(),
      profile,
    })
  }

  return (
    <main className="relative flex min-h-screen items-center justify-center bg-[#F0F2F8] px-6 py-10">
      <LoginBackground />

      <form
        onSubmit={handleSubmit}
        className="relative z-10 flex min-h-[600px] w-full max-w-[920px] overflow-hidden rounded-[24px] bg-white shadow-[0_24px_80px_rgba(49,92,170,0.16),0_4px_24px_rgba(0,0,0,0.08)]"
      >
        <section className="relative hidden w-[42%] shrink-0 flex-col justify-between overflow-hidden bg-[#315CAA] p-10 lg:flex">
          <div className="absolute -right-20 -top-20 h-64 w-64 rounded-full bg-[#E1730A]/20" />
          <img src={logoPampapos} alt="PampaPós" className="h-16 w-auto object-contain object-left" />
          <div>
            <h1 className="mb-3 text-xl font-bold leading-snug text-white">
              Plataforma de Monitoramento
              <br />
              do Programa de Pós-Graduação
              <br />
              em Engenharia de Software
            </h1>
            <p className="text-sm leading-relaxed text-white/70">
              Discentes, orientadores e coordenação: planos, créditos, prazos e produções em um só lugar.
            </p>
          </div>
          <div className="rounded-2xl border border-white/20 bg-white/10 p-4">
            <p className="mb-2.5 text-[11px] font-semibold uppercase tracking-wide text-white/70">Próximos eventos</p>
            <div className="space-y-2">
              {[
                { event: 'Qualificação', student: 'Maria A. Silva', date: '15 jul', color: '#FFDCC6' },
                { event: 'Artigo SBES', student: 'Carla R. Souza', date: '01 ago', color: '#D8E2FF' },
                { event: 'Defesa', student: 'Patrícia Fonseca', date: '10 nov', color: '#D6FDE9' },
              ].map((item) => (
                <div key={`${item.event}-${item.date}`} className="flex items-center gap-2.5">
                  <span className="shrink-0 rounded-md px-2 py-0.5 text-[10px] font-bold" style={{ backgroundColor: `${item.color}30`, color: item.color }}>
                    {item.date}
                  </span>
                  <div className="min-w-0">
                    <p className="truncate text-xs font-medium text-white/85">{item.event}</p>
                    <p className="truncate text-[10px] text-white/50">{item.student}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
          <p className="text-xs font-semibold tracking-wide text-white">Universidade Federal do Pampa · Campus Alegrete</p>
        </section>

        <section className="flex flex-1 flex-col justify-center px-8 py-10 sm:px-10">
          <div className="mb-6">
            <h2 className="mb-1 text-2xl font-bold text-[#E1730A]">Bem-vindo(a) de volta</h2>
            <p className="text-sm font-medium text-[#44474F]">Acesse com suas credenciais institucionais.</p>
          </div>

          <div className="mb-5">
            <p className="mb-2.5 text-xs font-semibold uppercase tracking-wide text-[#44474F]">Selecione seu perfil</p>
            <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
              {PROFILE_OPTIONS.map((option) => {
                const Icon = option.icon
                const isSelected = profile === option.value
                return (
                  <button
                    key={option.value}
                    type="button"
                    onClick={() => setProfile(option.value)}
                    className={`flex flex-col items-center gap-1.5 rounded-2xl border-2 px-2 py-3 transition ${isSelected ? 'scale-[1.03] border-[#315CAA] bg-[#EEF3FF] shadow-md' : 'border-[#EFEDF1] bg-[#FAFAFA] hover:border-[#D8E2FF]'}`}
                  >
                    <span className={`flex h-9 w-9 items-center justify-center rounded-full ${isSelected ? 'bg-[#315CAA] text-white' : 'bg-[#FFE8D0] text-[#E1730A]'}`}>
                      <Icon size={18} />
                    </span>
                    <span className={`text-center text-xs font-semibold leading-tight ${isSelected ? 'text-[#0F4491]' : 'text-[#44474F]'}`}>{option.label}</span>
                    <span className={`text-center text-[10px] leading-tight ${isSelected ? 'text-[#315CAA]' : 'text-[#717182]'}`}>{option.description}</span>
                  </button>
                )
              })}
            </div>
          </div>

          <button
            type="button"
            className="mb-4 flex w-full items-center justify-center gap-2.5 rounded-xl border border-[#E9E7EC] bg-white py-2.5 text-sm font-medium text-[#1B1B1F] transition hover:border-[#315CAA] hover:bg-[#F6F8FF] hover:shadow-sm"
          >
            <GoogleIcon />
            Continuar com o Google
          </button>

          <div className="mb-4 flex items-center gap-3">
            <div className="h-px flex-1 bg-[#EFEDF1]" />
            <span className="text-[11px] font-medium text-[#717182]">ou entre com e-mail</span>
            <div className="h-px flex-1 bg-[#EFEDF1]" />
          </div>

          <div className="mb-4 space-y-3">
            <div>
              <label htmlFor="login-email" className="mb-1.5 block text-xs font-semibold text-[#1B1B1F]">
                E-mail institucional
              </label>
              <input
                id="login-email"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                className="w-full rounded-xl border border-[#E9E7EC] bg-[#FAFAFA] px-3.5 py-2.5 text-sm transition focus:border-[#315CAA] focus:bg-white focus:outline-none focus:ring-2 focus:ring-[#315CAA]/15"
                placeholder={`usuario@${INSTITUTIONAL_EMAIL_SUFFIX}`}
              />
            </div>
            <div>
              <div className="mb-1.5 flex items-center justify-between">
                <label htmlFor="login-password" className="text-xs font-semibold text-[#1B1B1F]">
                  Senha
                </label>
                <Link to="/esqueci-senha" className="text-xs text-[#315CAA] hover:text-[#0F4491] hover:underline">
                  Esqueci minha senha
                </Link>
              </div>
              <div className="relative">
                <input
                  id="login-password"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  className="w-full rounded-xl border border-[#E9E7EC] bg-[#FAFAFA] px-3.5 py-2.5 pr-10 text-sm transition focus:border-[#315CAA] focus:bg-white focus:outline-none focus:ring-2 focus:ring-[#315CAA]/15"
                  placeholder="Digite sua senha"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((value) => !value)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 rounded-md text-[#C5C6D0] transition hover:text-[#44474F]"
                  aria-label={showPassword ? 'Ocultar senha' : 'Mostrar senha'}
                >
                  {showPassword ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
              </div>
            </div>
          </div>

          {errorMessage && <p className="mb-3 rounded-lg bg-[#FFDAD6] p-3 text-xs font-medium text-[#BA1A1A]">{errorMessage}</p>}

          <button type="submit" className="w-full rounded-xl bg-[#315CAA] py-3 text-sm font-bold text-white shadow-[0_8px_24px_rgba(49,92,170,0.28)] transition hover:bg-[#274d91]">
            Entrar na plataforma
          </button>

          <p className="mt-4 text-center text-xs text-[#717182]">
            Primeiro acesso?{' '}
            <Link to="/solicitar-cadastro" className="font-semibold text-[#315CAA] hover:underline">
              Criar conta
            </Link>
          </p>
          <Link to="/politica-privacidade" className="mt-3 text-center text-xs text-[#717182] underline-offset-2 hover:underline">
            Política de privacidade
          </Link>
        </section>
      </form>

      <p className="absolute bottom-5 w-full text-center text-xs text-[#A0A0B0]">
        Universidade Federal do Pampa · Campus Alegrete · PPGES 2026
      </p>
    </main>
  )
}
