import { useEffect, useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'

import { getWorkPlanTemplates, createWorkPlanTemplate } from '@/features/work-plan/workPlanTemplateService'
import type { WorkPlanTemplate } from '@/features/work-plan/workPlanTemplateTypes'

export default function WorkPlanTemplatesPage() {
  const [templates, setTemplates] = useState<WorkPlanTemplate[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [isCreating, setIsCreating] = useState(false)
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')

  useEffect(() => {
    let active = true

    getWorkPlanTemplates()
      .then((loadedTemplates) => {
        if (active) setTemplates(loadedTemplates)
      })
      .catch(() => {
        if (active) setError('Não foi possível carregar os modelos de plano.')
      })
      .finally(() => {
        if (active) setIsLoading(false)
      })

    return () => {
      active = false
    }
  }, [])

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!title.trim()) return

    setError(null)
    try {
      const created = await createWorkPlanTemplate(title.trim(), description.trim())
      setTemplates((current) => [...current, created])
      setTitle('')
      setDescription('')
      setIsCreating(false)
    } catch {
      setError('Não foi possível criar o modelo de plano.')
    }
  }

  return (
    <main className="mx-auto w-full max-w-5xl space-y-8 p-8">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <Link to="/configuracoes" className="text-body-medium text-primary hover:underline">
            ← Configurações
          </Link>
          <h1 className="mt-4 text-headline-small font-semibold text-on-surface">Modelos de plano de estudos</h1>
          <p className="mt-2 max-w-2xl text-body-large text-muted-foreground">
            Escolha um modelo para editar a mesma estrutura usada no plano de estudos dos discentes.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setIsCreating((current) => !current)}
          className="rounded-lg bg-primary px-5 py-3 text-label-large font-semibold text-white hover:bg-primary/90"
        >
          + Novo modelo
        </button>
      </header>

      {error && <p className="rounded-lg border border-error/30 bg-error-container p-4 text-body-medium text-on-error-container">{error}</p>}

      {isCreating && (
        <form onSubmit={(event) => void handleCreate(event)} className="space-y-4 rounded-xl border border-outline bg-surface p-6 shadow-sm">
          <div>
            <h2 className="text-title-large font-semibold text-on-surface">Novo modelo</h2>
            <p className="mt-1 text-body-medium text-muted-foreground">Depois, abra o modelo para montar atividades previstas e tarefas.</p>
          </div>
          <input
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            required
            placeholder="Nome do modelo"
            className="w-full rounded-lg border border-outline bg-surface px-4 py-3 text-body-large text-on-surface outline-none focus:ring-2 focus:ring-ring"
          />
          <textarea
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            rows={3}
            placeholder="Quando este modelo deve ser usado?"
            className="w-full rounded-lg border border-outline bg-surface px-4 py-3 text-body-large text-on-surface outline-none focus:ring-2 focus:ring-ring"
          />
          <div className="flex gap-3">
            <button type="submit" className="rounded-lg bg-primary px-5 py-3 text-label-large font-semibold text-white hover:bg-primary/90">
              Criar modelo
            </button>
            <button type="button" onClick={() => setIsCreating(false)} className="rounded-lg bg-surface-container px-5 py-3 text-label-large font-semibold text-on-surface hover:bg-surface-container-high">
              Cancelar
            </button>
          </div>
        </form>
      )}

      {isLoading ? (
        <p className="py-12 text-center text-body-large text-muted-foreground">Carregando modelos...</p>
      ) : templates.length === 0 ? (
        <div className="rounded-xl border border-dashed border-outline bg-surface-container-low p-12 text-center">
          <h2 className="text-title-large font-semibold text-on-surface">Nenhum modelo cadastrado</h2>
          <p className="mt-2 text-body-large text-muted-foreground">Crie um modelo para definir a estrutura inicial dos novos planos.</p>
        </div>
      ) : (
        <div className="grid gap-5 md:grid-cols-2">
          {templates.map((template) => (
            <Link
              key={template.work_plan_template_id}
              to={`/modelos-plano/${template.work_plan_template_id}`}
              className="group rounded-xl border border-outline bg-surface p-6 shadow-sm transition hover:-translate-y-0.5 hover:border-primary hover:shadow-md focus-visible:outline-none focus-visible:ring-3 focus-visible:ring-ring"
            >
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h2 className="text-title-large font-semibold text-on-surface group-hover:text-primary">{template.title}</h2>
                  <p className="mt-2 text-body-medium text-muted-foreground">
                    {template.description || 'Estrutura inicial do plano de estudos.'}
                  </p>
                </div>
                <span className="rounded-full bg-primary-container px-3 py-1 text-label-medium font-semibold text-on-primary-container">Ativo</span>
              </div>
              <p className="mt-6 text-label-large font-semibold text-primary">Editar estrutura →</p>
            </Link>
          ))}
        </div>
      )}
    </main>
  )
}
