import type { ReactNode } from 'react'
import {
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Info,
  Loader2,
  Inbox,
  MoreHorizontal,
  Plus,
  ArrowRight,
  Sparkles,
  Zap,
  ShieldCheck,
  GraduationCap,
  LayoutDashboard,
  ClipboardList,
} from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardAction,
  CardContent,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Checkbox } from '@/components/ui/checkbox'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import { Alert, AlertTitle, AlertDescription } from '@/components/ui/alert'
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import {
  Table,
  TableBody,
  TableCell,
  TableFooter,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { Skeleton } from '@/components/ui/skeleton'
import {
  Pagination,
  PaginationContent,
  PaginationItem,
  PaginationLink,
  PaginationNext,
  PaginationPrevious,
} from '@/components/ui/pagination'

function Wordmark({ className = '' }: { className?: string }) {
  return (
    <span className={`font-heading font-bold tracking-tight ${className}`}>
      <span className="text-primary">PPG</span>
      <span className="text-brand">ES</span>
    </span>
  )
}

function EyebrowPill({ children }: { children: ReactNode }) {
  return (
    <span className="inline-flex items-center gap-2 rounded-full border border-primary/15 bg-primary/8 px-3 py-1 font-mono text-xs font-medium tracking-[0.1em] text-primary uppercase">
      <Sparkles className="size-3.5 text-brand" />
      {children}
    </span>
  )
}

function TopNav() {
  return (
    <header className="sticky top-0 z-30 border-b border-border/70 bg-background/80 backdrop-blur-md">
      <div className="w-full flex h-16 items-center justify-between px-6">
        <Wordmark className="text-xl" />
        <nav className="hidden items-center gap-7 text-sm text-muted-foreground md:flex">
          <a href="#componentes" className="transition-colors hover:text-foreground">
            Componentes
          </a>
          <a href="#tokens" className="transition-colors hover:text-foreground">
            Tokens
          </a>
          <a href="#dominio" className="transition-colors hover:text-foreground">
            Domínio
          </a>
        </nav>
        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" className="hidden sm:inline-flex">
            Entrar
          </Button>
          <Button size="sm">
            Acessar painel <ArrowRight />
          </Button>
        </div>
      </div>
    </header>
  )
}

function MiniDashboard() {
  return (
    <div className="relative">
      <div className="absolute -inset-6 -z-10 rounded-[2rem] bg-primary-container opacity-60 blur-2xl" />
      <Card className="shadow-level3">
        <CardHeader className="border-b">
          <CardTitle className="flex items-center gap-2 text-base">
            <GraduationCap className="size-4 text-primary" /> Ana Beatriz Silva
          </CardTitle>
          <CardDescription>Mestrado · 2024.PPGES.0042</CardDescription>
          <CardAction>
            <Badge variant="warning">Em prorrogação</Badge>
          </CardAction>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <div className="mb-1.5 flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Créditos</span>
              <span className="font-medium tabular-nums">20 / 24</span>
            </div>
            <div className="h-2 overflow-hidden rounded-full bg-secondary">
              <div className="h-full w-[83%] rounded-full bg-primary" />
            </div>
          </div>
          <div className="grid gap-2">
            {[
              ['Qualificação', true],
              ['Proficiência', true],
              ['Estágio de docência', false],
              ['Defesa', false],
            ].map(([item, done]) => (
              <div
                key={item as string}
                className="flex items-center justify-between rounded-sm bg-surface px-3 py-2 text-sm"
              >
                <span>{item}</span>
                {done ? (
                  <Badge variant="success">Cumprido</Badge>
                ) : (
                  <Badge variant="neutral">Pendente</Badge>
                )}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

function Hero() {
  return (
    <section className="w-full grid items-center gap-12 px-6 py-16 lg:grid-cols-2 lg:py-24">
      <div>
        <EyebrowPill>Plataforma de acompanhamento</EyebrowPill>
        <h1 className="mt-5 font-heading text-display-small sm:text-display-medium">
          Acompanhe a pós-graduação,{' '}
          <span className="text-primary">do ingresso à defesa</span>.
        </h1>
        <p className="mt-5 max-w-lg text-lg text-muted-foreground">
          O PampaPós reúne discentes, planos de trabalho, créditos, produção e prazos
          em um só lugar, com decisões acadêmicas inferidas automaticamente.
        </p>
        <div className="mt-8 flex flex-wrap items-center gap-3">
          <Button size="lg">
            Acessar painel <ArrowRight />
          </Button>
          <Button size="lg" variant="outline" asChild>
            <a href="#componentes">Ver componentes</a>
          </Button>
        </div>
        <p className="mt-8 font-mono text-xs tracking-wide text-muted-foreground uppercase">
          Material 3 · Identidade PPGES · Poppins + Inter
        </p>
      </div>
      <MiniDashboard />
    </section>
  )
}

function FeatureGrid() {
  const features = [
    {
      icon: Zap,
      title: 'Situação inferida',
      desc: 'O motor lógico decide aptidão à defesa e elegibilidade a partir dos fatos.',
    },
    {
      icon: ShieldCheck,
      title: 'Validação rastreável',
      desc: 'Cada atividade creditável passa por validação da coordenação.',
    },
    {
      icon: ClipboardList,
      title: 'Checklist de integralização',
      desc: 'Acompanhe cada requisito do ingresso à versão final.',
    },
  ]
  return (
    <div className="grid gap-5 md:grid-cols-3">
      {features.map(({ icon: Icon, title, desc }) => (
        <div
          key={title}
          className="rounded-md bg-card p-6 shadow-level1 transition-shadow duration-200 ease-standard hover:shadow-level2"
        >
          <span className="flex size-11 items-center justify-center rounded-lg bg-primary-container text-on-primary-container">
            <Icon className="size-5" />
          </span>
          <h3 className="mt-4 text-base font-semibold">{title}</h3>
          <p className="mt-1.5 text-sm text-muted-foreground">{desc}</p>
        </div>
      ))}
    </div>
  )
}

function Section({
  id,
  eyebrow,
  title,
  description,
  children,
}: {
  id?: string
  eyebrow: string
  title: string
  description?: string
  children: ReactNode
}) {
  return (
    <section id={id} className="w-full px-6 py-14">
      <div className="mb-8 max-w-2xl">
        <p className="mb-3 flex items-center gap-3 font-mono text-xs tracking-[0.12em] text-muted-foreground uppercase">
          <span className="h-px w-6 bg-brand" />
          {eyebrow}
        </p>
        <h2 className="font-heading text-headline-medium">{title}</h2>
        {description && <p className="mt-2 text-muted-foreground">{description}</p>}
      </div>
      {children}
    </section>
  )
}

function Panel({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="rounded-md bg-card p-6 shadow-level1">
      <h3 className="mb-5 text-title-small text-muted-foreground">{title}</h3>
      {children}
    </div>
  )
}

function Buttons() {
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center gap-3">
        <Button>Cadastrar</Button>
        <Button variant="brand">Validar atividade</Button>
        <Button variant="secondary">Filtrar</Button>
        <Button variant="elevated">Elevado</Button>
        <Button variant="outline">Exportar</Button>
        <Button variant="ghost">Cancelar</Button>
        <Button variant="destructive">Remover</Button>
        <Button variant="link">Ver detalhes</Button>
      </div>
      <div className="flex flex-wrap items-center gap-3">
        <Button size="sm">Pequeno</Button>
        <Button>Padrão</Button>
        <Button size="lg">Grande</Button>
        <Button>
          <Plus /> Com ícone
        </Button>
        <Button disabled>Desabilitado</Button>
        <Button disabled>
          <Loader2 className="animate-spin" /> Salvando
        </Button>
      </div>
    </div>
  )
}

function FormCard() {
  return (
    <div className="grid max-w-xl gap-5">
      <div className="grid gap-1.5">
        <Label htmlFor="tipo">Tipo de atividade</Label>
        <Input id="tipo" placeholder="Selecione ou digite" />
        <p className="text-xs text-muted-foreground">
          Categorias são definidas pela coordenação.
        </p>
      </div>
      <div className="grid gap-1.5">
        <Label htmlFor="titulo">
          Título da produção <span className="text-destructive">*</span>
        </Label>
        <Input id="titulo" aria-invalid placeholder="Título" />
        <p className="text-xs text-destructive">Informe um título válido.</p>
      </div>
      <div className="grid gap-1.5">
        <Label htmlFor="veiculo">Veículo</Label>
        <Select>
          <SelectTrigger id="veiculo" className="w-full">
            <SelectValue placeholder="Selecione o veículo" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="evento">Evento</SelectItem>
            <SelectItem value="periodico">Periódico</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <div className="grid gap-1.5">
        <Label htmlFor="obs">Observação</Label>
        <Textarea id="obs" placeholder="Nuance qualitativa que nenhuma métrica captura" />
      </div>
      <div className="flex items-center gap-2">
        <Checkbox id="comprovante" defaultChecked />
        <Label htmlFor="comprovante">Possui comprovante</Label>
      </div>
      <div className="grid gap-2">
        <Label>Regime</Label>
        <RadioGroup defaultValue="regular" className="flex gap-6">
          <div className="flex items-center gap-2">
            <RadioGroupItem value="regular" id="r-regular" />
            <Label htmlFor="r-regular">Regular</Label>
          </div>
          <div className="flex items-center gap-2">
            <RadioGroupItem value="especial" id="r-especial" />
            <Label htmlFor="r-especial">Especial</Label>
          </div>
        </RadioGroup>
      </div>
    </div>
  )
}

function Feedback() {
  return (
    <div className="grid gap-3">
      <Alert className="bg-success-bg text-success-foreground">
        <CheckCircle2 />
        <AlertTitle>Atividade validada</AlertTitle>
        <AlertDescription className="text-success-foreground/90">
          A produção foi aceita pela coordenação.
        </AlertDescription>
      </Alert>
      <Alert variant="destructive">
        <XCircle />
        <AlertTitle>Falha na validação</AlertTitle>
        <AlertDescription className="text-on-error-container/90">
          Comprovante ausente ou fora do período do curso.
        </AlertDescription>
      </Alert>
      <Alert className="bg-warning-bg text-warning-foreground">
        <AlertTriangle />
        <AlertTitle>Prazo próximo</AlertTitle>
        <AlertDescription className="text-warning-foreground/90">
          O prazo de integralização está próximo.
        </AlertDescription>
      </Alert>
      <Alert className="bg-info-bg text-info-foreground">
        <Info />
        <AlertTitle>Em prorrogação</AlertTitle>
        <AlertDescription className="text-info-foreground/90">
          A discente está em período de prorrogação.
        </AlertDescription>
      </Alert>
    </div>
  )
}

function ContainersAndNav() {
  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <Card>
        <CardHeader className="border-b">
          <CardTitle>Plano de estudos</CardTitle>
          <CardDescription>Etapa atual: Qualificação</CardDescription>
          <CardAction>
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" size="icon">
                  <MoreHorizontal />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end">
                <DropdownMenuLabel>Ações</DropdownMenuLabel>
                <DropdownMenuItem>Editar etapa</DropdownMenuItem>
                <DropdownMenuItem>Adicionar tarefa</DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem variant="destructive">Remover</DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </CardAction>
        </CardHeader>
        <CardContent className="text-muted-foreground">
          Acompanhe as tarefas e o progresso da discente nesta etapa.
          <div className="mt-4 flex items-center gap-3">
            <Dialog>
              <DialogTrigger asChild>
                <Button variant="outline" size="sm">
                  Abrir diálogo
                </Button>
              </DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>Confirmar desligamento</DialogTitle>
                  <DialogDescription>
                    Esta ação altera a situação da discente para Desligado.
                  </DialogDescription>
                </DialogHeader>
                <DialogFooter>
                  <DialogClose asChild>
                    <Button variant="ghost">Cancelar</Button>
                  </DialogClose>
                  <Button variant="destructive">Desligar</Button>
                </DialogFooter>
              </DialogContent>
            </Dialog>
          </div>
        </CardContent>
      </Card>

      <Card className="p-0">
        <div className="flex">
          <aside className="w-44 bg-sidebar p-2 text-sm">
            <a
              href="#"
              className="flex items-center gap-2 rounded-full bg-sidebar-accent px-3 py-2 text-label-large text-sidebar-accent-foreground"
            >
              <LayoutDashboard className="size-4" /> Painel
            </a>
            <a href="#" className="flex items-center gap-2 rounded-full px-3 py-2 text-muted-foreground hover:bg-muted">
              <GraduationCap className="size-4" /> Discentes
            </a>
            <a href="#" className="flex items-center gap-2 rounded-full px-3 py-2 text-muted-foreground hover:bg-muted">
              <ClipboardList className="size-4" /> Checklist
            </a>
          </aside>
          <div className="flex flex-1 items-end p-4">
            <Pagination className="justify-start">
              <PaginationContent>
                <PaginationItem>
                  <PaginationPrevious href="#" />
                </PaginationItem>
                <PaginationItem>
                  <PaginationLink href="#" isActive>
                    1
                  </PaginationLink>
                </PaginationItem>
                <PaginationItem>
                  <PaginationLink href="#">2</PaginationLink>
                </PaginationItem>
                <PaginationItem>
                  <PaginationNext href="#" />
                </PaginationItem>
              </PaginationContent>
            </Pagination>
          </div>
        </div>
      </Card>
    </div>
  )
}

function EmptyAndLoading() {
  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <Card>
        <CardContent className="flex flex-col items-center gap-3 py-12 text-center">
          <Inbox className="size-10 text-outline" strokeWidth={1.5} />
          <h3 className="text-lg font-semibold">Nenhuma atividade creditável</h3>
          <p className="max-w-xs text-sm text-muted-foreground">
            Cadastre a primeira atividade para começar.
          </p>
          <Button>
            <Plus /> Cadastrar atividade
          </Button>
        </CardContent>
      </Card>
      <Card>
        <CardContent className="space-y-3 py-6">
          <div className="flex items-center gap-3">
            <Skeleton className="size-10 rounded-full" />
            <div className="flex-1 space-y-2">
              <Skeleton className="h-3.5 w-1/2" />
              <Skeleton className="h-3 w-1/3" />
            </div>
          </div>
          <Skeleton className="h-3 w-full" />
          <Skeleton className="h-3 w-5/6" />
          <div className="flex items-center gap-2 pt-2 text-sm text-muted-foreground">
            <Loader2 className="size-5 animate-spin text-primary" /> Carregando...
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

function DomainComponents() {
  return (
    <div className="space-y-8">
      <div className="flex flex-wrap gap-3">
        <Badge variant="info">Regular</Badge>
        <Badge variant="warning">Em prorrogação</Badge>
        <Badge variant="success">Concluído</Badge>
        <Badge variant="destructive">Desligado</Badge>
        <Badge variant="success">Cumprido</Badge>
        <Badge variant="neutral">Pendente</Badge>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="overflow-hidden p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Origem</TableHead>
                <TableHead>Grupo</TableHead>
                <TableHead className="text-right">Créditos</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              <TableRow>
                <TableCell>Eng. de Software Experimental</TableCell>
                <TableCell>Grupo II</TableCell>
                <TableCell className="text-right tabular-nums">4</TableCell>
              </TableRow>
              <TableRow>
                <TableCell>Sistemas Distribuídos</TableCell>
                <TableCell>Grupo I</TableCell>
                <TableCell className="text-right tabular-nums">4</TableCell>
              </TableRow>
              <TableRow>
                <TableCell>Artigo em periódico</TableCell>
                <TableCell>Produção</TableCell>
                <TableCell className="text-right tabular-nums">2</TableCell>
              </TableRow>
            </TableBody>
            <TableFooter>
              <TableRow>
                <TableCell colSpan={2}>Total</TableCell>
                <TableCell className="text-right tabular-nums">10</TableCell>
              </TableRow>
            </TableFooter>
          </Table>
        </Card>

        <Card className="overflow-hidden p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Item do checklist</TableHead>
                <TableHead className="text-right">Situação</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {[
                ['Créditos mínimos', 'ok'],
                ['Proficiência', 'ok'],
                ['Qualificação', 'ok'],
                ['Estágio de docência', 'pend'],
                ['Seminário de andamento', 'ok'],
                ['Defesa', 'pend'],
                ['Versão final', 'pend'],
              ].map(([item, status]) => (
                <TableRow key={item}>
                  <TableCell>{item}</TableCell>
                  <TableCell className="text-right">
                    {status === 'ok' ? (
                      <Badge variant="success">Cumprido</Badge>
                    ) : (
                      <Badge variant="neutral">Pendente</Badge>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </Card>
      </div>
    </div>
  )
}

function PaletteStrip() {
  const ramp = [
    ['#315CAA', 'primary · P40'],
    ['#D8E2FF', 'primary-container · P90'],
    ['#DBE2F9', 'secondary-container · S90'],
    ['#964900', 'tertiary · T40'],
    ['#FFDCC6', 'tertiary-container · T90'],
    ['#BA1A1A', 'error · E40'],
    ['#FFDAD6', 'error-container · E90'],
    ['#FAF8FD', 'surface · N98'],
    ['#EFEDF1', 'surface-container · N94'],
  ]
  return (
    <div className="grid gap-5 md:grid-cols-2">
      <Panel title="Papéis de cor M3 (seeds: azul #1F4E9B e laranja #F58220 da PPGES)">
        <div className="grid grid-cols-3 gap-2">
          {ramp.map(([hex, name]) => (
            <div key={hex} className="overflow-hidden rounded-sm border border-border">
              <div className="h-12" style={{ background: hex }} />
              <div className="px-2 py-1 font-mono text-[10px] text-muted-foreground">
                {name}
              </div>
            </div>
          ))}
        </div>
      </Panel>
      <Panel title="Escala tipográfica M3">
        <div className="space-y-3">
          <p className="font-heading text-headline-large">Headline · Poppins</p>
          <p className="font-heading text-title-large">Title large · Poppins</p>
          <p className="text-body-large">
            Body large · Inter. Acompanhamento contínuo da pós-graduação.
          </p>
          <p className="text-label-large text-muted-foreground">Label large · Inter</p>
          <p className="font-mono text-xs tracking-widest text-muted-foreground uppercase">
            mono · eyebrows & códigos
          </p>
        </div>
      </Panel>
    </div>
  )
}

export default function DesignSystem() {
  return (
    <div className="min-h-screen bg-background">
      <TopNav />
      <Hero />

      <Section
        id="componentes"
        eyebrow="Sistema"
        title="Um sistema, do átomo à página"
        description="Componentes reais do shadcn/ui seguindo o Material 3, com a paleta da PPGES."
      >
        <FeatureGrid />
      </Section>

      <Section eyebrow="01 — Botões" title="Botões">
        <Panel title="Variantes, tamanhos e estados">
          <Buttons />
        </Panel>
      </Section>

      <Section eyebrow="02 — Formulário" title="Campos de formulário">
        <Panel title="Cadastrar atividade creditável">
          <FormCard />
        </Panel>
      </Section>

      <Section eyebrow="03 — Feedback" title="Alertas e avisos">
        <Feedback />
      </Section>

      <Section eyebrow="04 — Containers & navegação" title="Containers e navegação">
        <ContainersAndNav />
      </Section>

      <Section eyebrow="05 — Estados" title="Estados vazios e de carga">
        <EmptyAndLoading />
      </Section>

      <Section id="tokens" eyebrow="Tokens" title="Fundamentos visuais">
        <PaletteStrip />
      </Section>

      <Section id="dominio" eyebrow="06 — Domínio" title="Componentes de domínio">
        <DomainComponents />
      </Section>

      <footer className="border-t border-border">
        <div className="w-full flex flex-col items-center justify-between gap-3 px-6 py-8 text-sm text-muted-foreground sm:flex-row">
          <Wordmark className="text-base" />
          <span>Design system do PampaPós · Identidade PPGES</span>
        </div>
      </footer>
    </div>
  )
}
