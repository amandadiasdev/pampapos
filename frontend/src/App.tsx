import type { ReactNode } from 'react'
import { useState } from 'react'
import { BrowserRouter, Link, Navigate, Route, Routes, useLocation, useNavigate, useParams } from 'react-router-dom'
import { Award, BarChart2, Bell, BookOpen, Calendar, ClipboardList, GraduationCap, LayoutDashboard, LogOut, Microscope, Settings, UserCheck, Users } from 'lucide-react'

import Login, { type LoginData, type UserProfile } from './pages/Login'
import FirstAccess from './pages/FirstAccess'
import ForgotPassword from './pages/ForgotPassword'
import Checklist from './pages/Checklist'
import Creditos from './pages/Creditos'
import DefenseEligibility from './pages/DefenseEligibility'
import MilestonesPage from './pages/Milestones'
import MyActivities from './pages/MyActivities'
import ProgramConfigPage from './pages/ProgramConfig'
import RegisterProduction from './pages/RegisterProduction'
import Advisors from './pages/Advisors'
import AdvisorDashboard from './pages/AdvisorDashboard'
import StudentDashboard from './pages/StudentDashboard'
import CoordinationDashboard from './pages/CoordinationDashboard'
import AdvisorStudentDetails from './pages/AdvisorStudentDetails'
import SituacaoAcademica from './pages/SituacaoAcademica'
import ValidateActivities from './pages/ValidateActivities'
import Venues from './pages/Venues'
import WorkPlanPage from './pages/WorkPlan'
import StageTemplatesPage from './pages/StageTemplates'
import WorkPlanTemplatesPage from './pages/WorkPlanTemplates'
import logoPampapos from './assets/logo-4-escura.png'
import DeadlineExtensions from './pages/DeadlineExtensions'
import EnrollmentLockAndLeave from './pages/EnrollmentLockAndLeave'
import StudentDetails from './pages/StudentDetails'
import Examinations from './pages/Examinations'
import Normatives from './pages/Normatives'
import PlannedActivityDetails from './pages/PlannedActivityDetails'
import CoordinationReports from './pages/CoordinationReports'
import DataTransferPage from './pages/DataTransfer'
import SettingsPage from './pages/Settings'

const SESSION_STORAGE_KEY = 'pampapos.session.v1'
const DEFAULT_STUDENT_ID = '2026000001'

type AppSession = {
  email: string
  profile: UserProfile
  studentId: string
}

type NavItem = {
  icon: () => ReactNode
  label: string
  to: string
}

type NavSection = {
  title: string
  items: NavItem[]
}

const USER_PROFILES = ['student', 'advisor', 'coordinator'] as const

function isUserProfile(value: unknown): value is UserProfile {
  return (USER_PROFILES as readonly string[]).includes(value as string)
}

function getStoredSession(): AppSession | null {
  try {
    const raw = localStorage.getItem(SESSION_STORAGE_KEY)
    if (!raw) {
      return null
    }
    const parsed = JSON.parse(raw) as { email?: string; profile?: unknown; studentId?: string }
    const { profile } = parsed
    if (typeof parsed.email === 'string' && isUserProfile(profile)) {
      const studentId = typeof parsed.studentId === 'string' && parsed.studentId.length > 0 ? parsed.studentId : DEFAULT_STUDENT_ID
      return {
        email: parsed.email,
        profile,
        studentId,
      }
    }
  } catch {
    return null
  }

  return null
}

function MenuSection({ title, items, activePath }: { title: string; items: NavItem[]; activePath: string }) {
  return (
    <div>
      <p className="sr-only">{title}</p>
      <nav className="space-y-1">
        {items.map((item) => {
          const isActive = activePath === item.to || activePath.startsWith(`${item.to}/`)
          return (
            <Link
              key={item.to}
              to={item.to}
              className={`flex min-h-13 items-center gap-3 rounded-full px-4 py-3 text-base transition-colors [&_svg]:size-5 [&_svg]:shrink-0 ${isActive ? 'bg-[#D8E2FF] font-medium text-[#0F4491]' : 'text-[#44474F] hover:bg-[#F5F3F7] hover:text-[#1B1B1F]'
                }`}
            >
              {item.icon()}
              <span>{item.label}</span>
            </Link>
          )
        })}
      </nav>
    </div>
  )
}

function AppLayout({
  session,
  onLogout,
  children,
}: {
  session: AppSession
  onLogout: () => void
  children: React.ReactNode
}) {
  const location = useLocation()
  const studentId = session.studentId || DEFAULT_STUDENT_ID
  const navByProfile = getNavigation(session.profile, studentId)

  function signOut() {
    onLogout()
  }

  const profileLabels: Record<UserProfile, string> = {
    student: 'Discente',
    advisor: 'Orientador',
    coordinator: 'Coordenação',
  }
  const profileSubtitles: Record<UserProfile, string> = {
    student: 'Mestrado · Matrícula 2026000001',
    advisor: 'Orientador · PPGES',
    coordinator: 'Coordenação · PPGES',
  }
  const activeItem = navByProfile.flatMap((section) => section.items).find((item) => {
    return location.pathname === item.to || location.pathname.startsWith(`${item.to}/`)
  })

  return (
    <div className="flex h-screen overflow-hidden bg-[#FAF8FD]">
      <aside className="hidden w-72 shrink-0 flex-col overflow-y-auto border-r border-[#E9E7EC] bg-white md:flex">
        <div className="border-b border-[#E9E7EC] p-5">
          <img src={logoPampapos} alt="PampaPós" className="h-10 w-auto object-contain object-left" />
        </div>
        <div className="flex-1 space-y-2 p-3">
          {navByProfile.map((section) => (
            <MenuSection
              key={section.title}
              title={section.title}
              items={section.items}
              activePath={location.pathname}
            />
          ))}
        </div>
        <div className="border-t border-[#E9E7EC] p-3">
          <div className="px-4 py-3">
            <p className="truncate text-sm font-medium text-[#1B1B1F]">{profileLabels[session.profile]}</p>
            <p className="truncate text-sm text-[#44474F]">{session.email}</p>
          </div>
          <button
            type="button"
            onClick={signOut}
            className="flex min-h-13 w-full items-center gap-3 rounded-full px-4 py-3 text-base text-[#44474F] transition-colors hover:bg-[#FFDAD6] hover:text-[#BA1A1A]"
          >
            <LogOut size={20} />
            Sair
          </button>
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col overflow-hidden">
        <header className="flex h-16 shrink-0 items-center justify-between border-b border-[#E9E7EC] bg-white px-8">
          <div className="min-w-0">
            <span className="text-title-medium text-[#1B1B1F]">{activeItem?.label ?? 'Início'}</span>
            <span className="ml-2 text-body-medium text-[#44474F]">· {profileSubtitles[session.profile]}</span>
          </div>
          <div className="flex items-center gap-2">
            <button type="button" className="relative rounded-full p-3 text-[#44474F] hover:bg-[#F5F3F7]" aria-label="Notificações">
              <Bell size={20} />
              <span className="absolute right-0.5 top-0.5 h-2 w-2 rounded-full bg-[#E1730A]" />
            </button>
            <span className="rounded-full bg-[#D8E2FF] px-3 py-1.5 text-sm font-medium text-[#0F4491]">
              {profileLabels[session.profile]}
            </span>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-6 md:p-8">{children}</main>
      </div>
    </div>
  )
}

function getNavigation(profile: UserProfile, studentId: string): NavSection[] {
  const withStudent = {
    credits: `/students/${studentId}/credits`,
    milestones: `/students/${studentId}/milestones`,
    checklist: `/students/${studentId}/checklist`,
    deadlineExtensions: `/students/${studentId}/deadline-extensions`,
    enrollmentLockAndLeave: `/students/${studentId}/enrollment-locks-and-leaves`,
    workPlan: `/students/${studentId}/work-plan`,
    examinations: `/students/${studentId}/examinations`,
  }

  if (profile === 'student') {
    return [
      {
        title: 'Geral',
        items: [
          { icon: () => <LayoutDashboard size={16} />, label: 'Início', to: '/dashboard' },
        ],
      },
      {
        title: 'Acompanhamento',
        items: [
          { icon: () => <BookOpen size={16} />, label: 'Plano de trabalho', to: withStudent.workPlan },
          { icon: () => <Award size={16} />, label: 'Créditos', to: withStudent.credits },
          { icon: () => <ClipboardList size={16} />, label: 'Atividades', to: '/minhas-atividades' },
          { icon: () => <Microscope size={16} />, label: 'Exames', to: withStudent.examinations },
          { icon: () => <Calendar size={16} />, label: 'Prazos', to: withStudent.deadlineExtensions },
        ],
      },
    ]
  }

  if (profile === 'advisor') {
    return [
      {
        title: 'Orientação',
        items: [
          { icon: () => <LayoutDashboard size={16} />, label: 'Início', to: '/dashboard' },
          { icon: () => <Users size={16} />, label: 'Orientandos', to: '/discentes' },
          { icon: () => <ClipboardList size={16} />, label: 'Atividades', to: '/minhas-atividades' },
          { icon: () => <Microscope size={16} />, label: 'Exames', to: withStudent.examinations },
        ],
      },
    ]
  }

  return [
    {
      title: 'Coordenação',
      items: [
        { icon: () => <LayoutDashboard size={16} />, label: 'Início', to: '/dashboard' },
        { icon: () => <GraduationCap size={16} />, label: 'Discentes', to: '/discentes' },
        { icon: () => <UserCheck size={16} />, label: 'Orientadores', to: '/orientadores' },
        { icon: () => <ClipboardList size={16} />, label: 'Validações', to: '/validar' },
        { icon: () => <Microscope size={16} />, label: 'Exames', to: '/exames' },
        { icon: () => <Calendar size={16} />, label: 'Prorrogações', to: '/deadline-extensions' },
        { icon: () => <BookOpen size={16} />, label: 'Veículos', to: '/veiculos' },
        { icon: () => <BarChart2 size={16} />, label: 'Relatórios', to: '/relatorios' },
        { icon: () => <Settings size={16} />, label: 'Configurações', to: '/configuracoes' },
      ],
    },
  ]
}

function CreditRoute({ enrollment }: { enrollment: string }) {
  return <Creditos enrollment={enrollment} />
}

function MilestonesRoute({ enrollment }: { enrollment: string }) {
  return <MilestonesPage enrollment={enrollment} />
}

function StudentActivitiesRoute({ studentId, isAdvisor }: { studentId: string; isAdvisor: boolean }) {
  return <MyActivities studentId={studentId} isAdvisor={isAdvisor} />
}

function ChecklistWithFallback() {
  return <Checklist />
}

function CreditsWithFallback({
  fallbackStudentId,
}: {
  fallbackStudentId: string
}) {
  const { enrollment } = useParams<{ enrollment: string }>()
  return <CreditRoute enrollment={enrollment || fallbackStudentId} />
}

function MilestonesWithFallback({
  fallbackStudentId,
}: {
  fallbackStudentId: string
}) {
  const { enrollment } = useParams<{ enrollment: string }>()
  return <MilestonesRoute enrollment={enrollment || fallbackStudentId} />
}

function WorkPlanWithFallback({
  fallbackStudentId,
  readOnly = false,
  actorRole,
  actorId,
}: {
  fallbackStudentId: string
  readOnly?: boolean
  actorRole: UserProfile
  actorId: string
}) {
  const { enrollment } = useParams<{ enrollment: string }>()
  return (
    <WorkPlanPage
      enrollment={enrollment || fallbackStudentId}
      readOnly={readOnly}
      actorRole={actorRole}
      actorId={actorId}
    />
  )
}

function StageTemplatesWithRouteParam() {
  const { templateId } = useParams<{ templateId: string }>()
  return <StageTemplatesPage templateId={templateId || ''} />
}

function PlannedActivityWithFallback({
  readOnly = false,
  actorRole,
  actorId,
}: {
  readOnly?: boolean
  actorRole: UserProfile
  actorId: string
}) {
  const { enrollment } = useParams<{ enrollment: string }>()
  void enrollment
  return <PlannedActivityDetails readOnly={readOnly} actorRole={actorRole} actorId={actorId} />
}

function DeadlineExtensionsWithFallback({
  fallbackStudentId,
  profile,
}: {
  fallbackStudentId: string
  profile: UserProfile
}) {
  const { enrollment } = useParams<{ enrollment: string }>()
  return <DeadlineExtensions profile={profile} enrollment={enrollment || fallbackStudentId} />
}

function PrivacyPolicyPage() {
  return (
    <main className="rounded-lg bg-surface p-6">
      <p className="text-title-medium">Política de Privacidade</p>
      <p className="text-body-medium text-muted-foreground">
        Esta página de privacidade será detalhada conforme o regulamento institucional.
      </p>
    </main>
  )
}

function FirstAccessRoute() {
  const navigate = useNavigate()

  function handleCreateAccount(payload: {
    enrollment: string
    email: string
    password: string
    profile: UserProfile
  }) {
    void payload
    navigate('/login', { replace: true })
  }

  return <FirstAccess onSubmit={handleCreateAccount} />
}

function RoleGate({
  allowedProfiles,
  activeProfile,
  fallbackRoute,
  children,
}: {
  allowedProfiles: UserProfile[]
  activeProfile: UserProfile
  fallbackRoute: string
  children: ReactNode
}) {
  if (!allowedProfiles.includes(activeProfile)) {
    return <Navigate to={fallbackRoute} replace />
  }
  return children
}

function getLandingPath(profile: UserProfile): string {
  void profile
  return '/dashboard'
}

export default function App() {
  const [session, setSession] = useState<AppSession | null>(() => getStoredSession())

  function clearSession() {
    localStorage.removeItem(SESSION_STORAGE_KEY)
    setSession(null)
  }

  function storeSession(next: LoginData) {
    const nextSession = {
      email: next.email,
      profile: next.profile,
      studentId: DEFAULT_STUDENT_ID,
    }
    localStorage.setItem(
      SESSION_STORAGE_KEY,
      JSON.stringify(nextSession),
    )
    setSession(nextSession)
  }

  if (!session) {
    return (
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login onSubmit={storeSession} />} />
          <Route path="/primeiro-acesso" element={<FirstAccessRoute />} />
          <Route path="/solicitar-cadastro" element={<FirstAccessRoute />} />
          <Route path="/esqueci-senha" element={<ForgotPassword />} />
          <Route path="/politica-privacidade" element={<PrivacyPolicyPage />} />
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </BrowserRouter>
    )
  }

  const studentId = session.studentId || DEFAULT_STUDENT_ID

  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <Navigate to={getLandingPath(session.profile)} replace />
            </AppLayout>
          }
        />
        <Route path="/login" element={<Navigate to={getLandingPath(session.profile)} replace />} />

        <Route
          path="/dashboard"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              {session.profile === 'student' && <StudentDashboard studentId={studentId} />}
              {session.profile === 'advisor' && <AdvisorDashboard actorId={session.email} />}
              {session.profile === 'coordinator' && <CoordinationDashboard />}
            </AppLayout>
          }
        />

        <Route
          path="/minhas-atividades"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <StudentActivitiesRoute studentId={studentId} isAdvisor={session.profile !== 'student'} />
            </AppLayout>
          }
        />
        <Route
          path="/cadastrar"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <RegisterProduction studentId={studentId} />
            </AppLayout>
          }
        />
        <Route
          path="/students/:enrollment/credits"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <CreditsWithFallback fallbackStudentId={studentId} />
            </AppLayout>
          }
        />
        <Route
          path="/students/:enrollment/milestones"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <MilestonesWithFallback fallbackStudentId={studentId} />
            </AppLayout>
          }
        />
        <Route
          path="/students/:enrollment/work-plan"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <WorkPlanWithFallback
                fallbackStudentId={studentId}
                readOnly={session.profile === 'student'}
                actorRole={session.profile}
                actorId={session.email}
              />
            </AppLayout>
          }
        />
        <Route
          path="/students/:enrollment/work-plan/activities/:stageId"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <PlannedActivityWithFallback
                readOnly={session.profile === 'student'}
                actorRole={session.profile}
                actorId={session.email}
              />
            </AppLayout>
          }
        />
        <Route
          path="/students/:enrollment/checklist"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <ChecklistWithFallback />
            </AppLayout>
          }
        />
        <Route
          path="/students/:enrollment/deadline-extensions"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <DeadlineExtensionsWithFallback fallbackStudentId={studentId} profile={session.profile} />
            </AppLayout>
          }
        />
        <Route
          path="/deadline-extensions"
          element={
            <RoleGate
              allowedProfiles={['advisor', 'coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <DeadlineExtensions profile={session.profile} enrollment={studentId} />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/students/:enrollment/enrollment-locks-and-leaves"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <EnrollmentLockAndLeave profile={session.profile} enrollment={studentId} />
            </AppLayout>
          }
        />
        <Route
          path="/enrollment-locks-and-leaves"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <EnrollmentLockAndLeave profile={session.profile} enrollment={studentId} />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/validar"
          element={
            <RoleGate allowedProfiles={['coordinator']} activeProfile={session.profile} fallbackRoute={getLandingPath(session.profile)}>
              <AppLayout session={session} onLogout={clearSession}>
                <ValidateActivities />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/veiculos"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <Venues />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/configuracoes"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <SettingsPage />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/configuracoes/programa"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <ProgramConfigPage />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/configuracoes/dados"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <DataTransferPage actorId={session.email} />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/defesa"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <DefenseEligibility />
            </AppLayout>
          }
        />
        <Route
          path="/discentes"
          element={
            <RoleGate
              allowedProfiles={['advisor', 'coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <SituacaoAcademica mode="list" actorRole={session.profile} actorId={session.email} />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/orientandos/:enrollment"
          element={
            <RoleGate
              allowedProfiles={['advisor']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <AdvisorStudentDetails actorId={session.email} />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/students/:enrollment/details"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <StudentDetails fallbackStudentId={studentId} />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/orientadores"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <Advisors />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/cadastrar-discente"
          element={<Navigate to="/discentes" replace />}
        />
        <Route
          path="/situacao"
          element={<Navigate to="/discentes" replace />}
        />
        <Route
          path="/registro-banca"
          element={<Navigate to="/exames" replace />}
        />
        <Route
          path="/normativas"
          element={<Navigate to="/configuracoes/normativas" replace />}
        />
        <Route
          path="/configuracoes/normativas"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <Normatives />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/exames"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <Examinations role="coordinator" fallbackEnrollment={studentId} />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/relatorios"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <CoordinationReports />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/students/:enrollment/examinations"
          element={
            <AppLayout session={session} onLogout={clearSession}>
              <Examinations
                role={session.profile === 'student' ? 'student' : session.profile === 'advisor' ? 'advisor' : 'coordinator'}
                fallbackEnrollment={studentId}
              />
            </AppLayout>
          }
        />
        <Route
          path="/registro-defesa"
          element={<Navigate to="/exames" replace />}
        />
        <Route
          path="/modelos-plano/:templateId"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <StageTemplatesWithRouteParam />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route
          path="/modelos-plano"
          element={
            <RoleGate
              allowedProfiles={['coordinator']}
              activeProfile={session.profile}
              fallbackRoute={getLandingPath(session.profile)}
            >
              <AppLayout session={session} onLogout={clearSession}>
                <WorkPlanTemplatesPage />
              </AppLayout>
            </RoleGate>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
