import { ChevronRight, Database, FileText, ListTree, SlidersHorizontal } from 'lucide-react'
import { Link } from 'react-router-dom'

const SETTINGS_OPTIONS = [
  {
    title: 'Parâmetros do programa',
    description: 'Configure créditos, produções, defesa, regimes e demais regras acadêmicas.',
    to: '/configuracoes/programa',
    icon: SlidersHorizontal,
  },
  {
    title: 'Modelos do plano de estudos',
    description: 'Organize atividades previstas e tarefas usadas na criação dos planos.',
    to: '/modelos-plano',
    icon: ListTree,
  },
  {
    title: 'Normativas e exigências',
    description: 'Cadastre instruções normativas e exigências usadas nos checklists acadêmicos.',
    to: '/configuracoes/normativas',
    icon: FileText,
  },
  {
    title: 'Importar e exportar dados',
    description: 'Transfira registros selecionados do programa em JSON ou CSV.',
    to: '/configuracoes/dados',
    icon: Database,
  },
] as const

export default function Settings() {
  return (
    <main className="mx-auto w-full max-w-5xl space-y-8">
      <header className="space-y-2">
        <h1 className="text-headline-medium text-on-surface">Configurações</h1>
        <p className="max-w-2xl text-body-large text-muted-foreground">
          Escolha uma área para configurar. Cada opção abre uma página dedicada.
        </p>
      </header>

      <nav className="space-y-4" aria-label="Áreas de configuração">
        {SETTINGS_OPTIONS.map((option) => {
          const Icon = option.icon
          return (
            <Link
              key={option.to}
              to={option.to}
              className="group flex min-h-32 w-full items-center gap-5 rounded-lg bg-card p-6 shadow-level1 transition-all hover:bg-surface-container-low hover:shadow-level2 focus-visible:outline-none focus-visible:ring-3 focus-visible:ring-ring focus-visible:ring-offset-2"
            >
              <span className="flex size-14 shrink-0 items-center justify-center rounded-md bg-primary-container text-on-primary-container">
                <Icon size={28} />
              </span>
              <span className="min-w-0 flex-1 space-y-1 text-left">
                <span className="block text-title-large text-on-surface">{option.title}</span>
                <span className="block text-body-large text-muted-foreground">{option.description}</span>
              </span>
              <ChevronRight className="shrink-0 text-muted-foreground transition-transform group-hover:translate-x-1" size={28} />
            </Link>
          )
        })}
      </nav>
    </main>
  )
}
