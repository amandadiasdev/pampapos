import { useEffect, useState } from 'react'
import { ArrowLeft, CheckCircle2, XCircle } from 'lucide-react'
import { Link } from 'react-router-dom'

import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { getProgramConfig, updateProgramConfig, type ProgramConfig } from '@/services/programConfig'

const DEFAULT_CONFIG_TEXT = '{}'

function parseList(value: string): string[] {
  return value
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)
}

function stringifyList(value: string[] | undefined): string {
  return (value || []).join(', ')
}

export default function ProgramConfigPage() {
  const [config, setConfig] = useState<ProgramConfig | null>(null)
  const [configText, setConfigText] = useState(DEFAULT_CONFIG_TEXT)
  const [isAdvancedOpen, setIsAdvancedOpen] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)

  useEffect(() => {
    let active = true

    async function loadConfig() {
      try {
        const loadedConfig = await getProgramConfig()
        if (active) {
          setConfig(loadedConfig)
          setConfigText(JSON.stringify(loadedConfig, null, 2))
        }
      } catch (caught: unknown) {
        if (active) {
          setError(caught instanceof Error ? caught.message : 'Erro ao carregar configurações.')
        }
      }
    }

    void loadConfig()
    return () => {
      active = false
    }
  }, [])

  function updateConfig(nextFields: Partial<ProgramConfig>) {
    if (!config) return
    const nextConfig = { ...config, ...nextFields }
    setConfig(nextConfig)
    setConfigText(JSON.stringify(nextConfig, null, 2))
    setSuccess(false)
    setError(null)
  }

  function updateNumberField(field: keyof ProgramConfig, value: string) {
    updateConfig({ [field]: Number(value) } as Partial<ProgramConfig>)
  }

  function updateRecordNumber(recordName: keyof ProgramConfig, key: string, value: string) {
    if (!config) return
    const currentRecord = (config[recordName] || {}) as Record<string, number>
    updateConfig({ [recordName]: { ...currentRecord, [key]: Number(value) } } as Partial<ProgramConfig>)
  }

  function updateNestedRecord(recordName: keyof ProgramConfig, values: Record<string, boolean | number | string>) {
    if (!config) return
    const currentRecord = (config[recordName] || {}) as Record<string, boolean | number | string>
    updateConfig({ [recordName]: { ...currentRecord, ...values } } as Partial<ProgramConfig>)
  }

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault()
    setError(null)
    setSuccess(false)

    if (!config) return

    let nextConfig = config
    if (isAdvancedOpen) {
      try {
        nextConfig = JSON.parse(configText) as ProgramConfig
      } catch {
        setError('JSON inválido.')
        return
      }
    }

    setIsSubmitting(true)
    try {
      const savedConfig = await updateProgramConfig(nextConfig)
      setConfig(savedConfig)
      setConfigText(JSON.stringify(savedConfig, null, 2))
      setSuccess(true)
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Erro ao salvar configurações.')
    } finally {
      setIsSubmitting(false)
    }
  }

  if (!config) {
    return (
      <main className="w-full p-6">
        <Card className="p-4 text-muted-foreground">Carregando configurações...</Card>
      </main>
    )
  }

  return (
    <main className="mx-auto w-full max-w-5xl space-y-6">
      <Link
        to="/configuracoes"
        className="inline-flex min-h-12 items-center gap-2 rounded-full px-4 text-label-large text-primary hover:bg-primary-container focus-visible:outline-none focus-visible:ring-3 focus-visible:ring-ring"
      >
        <ArrowLeft size={20} />
        Voltar para configurações
      </Link>
      <Card className="border border-[#E9E7EC] bg-white">
        <CardHeader className="p-4">
          <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Configurações do programa</CardTitle>
          <CardDescription className="text-xs text-[#44474F]">Parâmetros das Instruções Normativas usados pelas regras do sistema.</CardDescription>
        </CardHeader>
        <CardContent className="p-4 pt-0">
          <form className="space-y-6" onSubmit={handleSubmit}>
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
                <AlertDescription>Configurações salvas.</AlertDescription>
              </Alert>
            )}

            <Section title="IN II - Integralização dos Créditos">
              <NumberField label="Créditos totais mínimos" value={config.min_total} onChange={(value) => updateNumberField('min_total', value)} />
              <NumberField label="Créditos mínimos em disciplinas" value={config.min_from_courses} onChange={(value) => updateNumberField('min_from_courses', value)} />
              <NumberField label="Créditos restantes" value={config.remaining_credits} onChange={(value) => updateNumberField('remaining_credits', value)} />
              <NumberField
                label="Mínimo de estágio docência"
                value={config.teaching_internship_credits?.min || 0}
                onChange={(value) =>
                  updateConfig({
                    teaching_internship_credits: { ...config.teaching_internship_credits, min: Number(value) },
                  })
                }
              />
              <NumberField
                label="Máximo de estágio docência"
                value={config.teaching_internship_credits?.max || 0}
                onChange={(value) =>
                  updateConfig({
                    teaching_internship_credits: { ...config.teaching_internship_credits, max: Number(value) },
                  })
                }
              />
              {Object.entries(config.min_per_group || {}).map(([group, amount]) => (
                <NumberField
                  key={group}
                  label={`Créditos mínimos no Grupo ${group}`}
                  value={amount}
                  onChange={(value) => updateRecordNumber('min_per_group', group, value)}
                />
              ))}
            </Section>

            <Section title="IN III - Produções Científicas e Tecnológicas">
              <TextField label="Tipos ativos" value={stringifyList(config.active_types)} onChange={(value) => updateConfig({ active_types: parseList(value) })} />
              <TextField label="Escala Qualis" value={stringifyList(config.qualis_levels)} onChange={(value) => updateConfig({ qualis_levels: parseList(value) })} />
              {Object.entries(config.scores_by_type || {}).map(([type, score]) => (
                <NumberField key={type} label={`Pontuação do tipo ${type}`} value={score} onChange={(value) => updateRecordNumber('scores_by_type', type, value)} />
              ))}
              {Object.entries(config.score_bonus_by_qualis || {}).map(([qualis, score]) => (
                <NumberField key={qualis} label={`Bônus Qualis ${qualis}`} value={score} onChange={(value) => updateRecordNumber('score_bonus_by_qualis', qualis, value)} />
              ))}
              <NumberField
                label="Limite total de créditos por produção"
                value={config.production_credit_limits?.max_total || 0}
                onChange={(value) =>
                  updateConfig({ production_credit_limits: { ...config.production_credit_limits, max_total: Number(value) } })
                }
              />
              <NumberField
                label="Limite Qualis irrestrito"
                value={config.production_credit_limits?.max_unrestricted_qualis || 0}
                onChange={(value) =>
                  updateConfig({
                    production_credit_limits: { ...config.production_credit_limits, max_unrestricted_qualis: Number(value) },
                  })
                }
              />
            </Section>

            <Section title="IN IV - Defesa e Banca">
              <TextField label="Qualis aceitos para defesa" value={stringifyList(config.qualifying_qualis)} onChange={(value) => updateConfig({ qualifying_qualis: parseList(value) })} />
              <NumberField
                label="Mínimo de doutores na banca"
                value={Number(config.defense_requirements?.min_doctors || 0)}
                onChange={(value) => updateNestedRecord('defense_requirements', { min_doctors: Number(value) })}
              />
              <NumberField
                label="Mínimo de membros externos"
                value={Number(config.defense_requirements?.min_external_members || 0)}
                onChange={(value) => updateNestedRecord('defense_requirements', { min_external_members: Number(value) })}
              />
              <BooleanField
                label="Patente conta como alternativa à publicação"
                checked={Boolean(config.defense_requirements?.accepts_patent)}
                onChange={(checked) => updateNestedRecord('defense_requirements', { accepts_patent: checked })}
              />
              <BooleanField
                label="Coorientador exige membro extra na banca"
                checked={Boolean(config.defense_requirements?.requires_coadvisor_extra_member)}
                onChange={(checked) => updateNestedRecord('defense_requirements', { requires_coadvisor_extra_member: checked })}
              />
            </Section>

            <Section title="IN VI - Regimes de Discente">
              <NumberField label="Dígitos da matrícula" value={config.enrollment_digits} onChange={(value) => updateNumberField('enrollment_digits', value)} />
              <TextField label="Linhas de pesquisa" value={stringifyList(config.research_lines)} onChange={(value) => updateConfig({ research_lines: parseList(value) })} />
            </Section>

            <Section title="IN IX - Seminário de Andamento">
              <div className="md:col-span-2">
                <BooleanField label="Seminário obrigatório" checked={Boolean(config.progress_seminar?.required)} onChange={(checked) => updateNestedRecord('progress_seminar', { required: checked })} />
              </div>
              <div className="grid gap-4 md:col-span-2 lg:grid-cols-4">
                <NumberField label="Apresentações mínimas" value={Number(config.progress_seminar?.min_presentations || 0)} onChange={(value) => updateNestedRecord('progress_seminar', { min_presentations: Number(value) })} />
                <NumberField label="Créditos mínimos" value={Number(config.progress_seminar?.min_credits || 0)} onChange={(value) => updateNestedRecord('progress_seminar', { min_credits: Number(value) })} />
                <NumberField label="Créditos máximos" value={Number(config.progress_seminar?.max_credits || 0)} onChange={(value) => updateNestedRecord('progress_seminar', { max_credits: Number(value) })} />
                <NumberField label="Horas por crédito" value={Number(config.progress_seminar?.hours_per_credit || 0)} onChange={(value) => updateNestedRecord('progress_seminar', { hours_per_credit: Number(value) })} />
              </div>
            </Section>

            <Section title="IN I e IN VII - Docentes e Bolsas">
              <NumberField
                label="Produções avaliadas no credenciamento"
                value={config.faculty_accreditation?.best_outputs_count || 0}
                onChange={(value) =>
                  updateConfig({
                    faculty_accreditation: { ...config.faculty_accreditation, best_outputs_count: Number(value) },
                  })
                }
              />
              <NumberField
                label="Pontuação mínima permanente"
                value={config.faculty_accreditation?.permanent_min_score || 0}
                onChange={(value) =>
                  updateConfig({
                    faculty_accreditation: { ...config.faculty_accreditation, permanent_min_score: Number(value) },
                  })
                }
              />
              <NumberField
                label="Pontuação mínima colaborador"
                value={config.faculty_accreditation?.collaborator_min_score || 0}
                onChange={(value) =>
                  updateConfig({
                    faculty_accreditation: { ...config.faculty_accreditation, collaborator_min_score: Number(value) },
                  })
                }
              />
              <NumberField
                label="Membros mínimos da comissão de bolsas"
                value={Number(config.scholarship_committee?.min_members || 0)}
                onChange={(value) => updateNestedRecord('scholarship_committee', { min_members: Number(value) })}
              />
            </Section>

            <div className="space-y-3 rounded-md border border-[#E9E7EC] p-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="text-title-medium">Configurações avançadas</h2>
                  <p className="text-body-small text-muted-foreground">
                    Use o JSON apenas para ajustes que ainda não aparecem nos campos guiados.
                  </p>
                </div>
                <Button type="button" variant="outline" onClick={() => setIsAdvancedOpen((current) => !current)}>
                  {isAdvancedOpen ? 'Ocultar JSON' : 'Mostrar JSON'}
                </Button>
              </div>
              {isAdvancedOpen && (
                <Textarea
                  className="min-h-[360px] font-mono text-body-small"
                  value={configText}
                  onChange={(event) => {
                    setConfigText(event.target.value)
                    setSuccess(false)
                  }}
                />
              )}
            </div>
            <Button type="submit" disabled={isSubmitting}>
              Salvar configurações
            </Button>
          </form>
        </CardContent>
      </Card>
    </main>
  )
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="space-y-4 rounded-md border border-[#E9E7EC] bg-[#FAF8FD] p-4">
      <h2 className="text-sm font-semibold text-[#1B1B1F]">{title}</h2>
      <div className="grid gap-4 md:grid-cols-2">{children}</div>
    </section>
  )
}

function NumberField({ label, value, onChange }: { label: string; value: number; onChange: (value: string) => void }) {
  const id = label.toLowerCase().replaceAll(' ', '-')
  return (
    <div className="grid gap-2">
      <Label htmlFor={id}>{label}</Label>
      <Input id={id} type="number" value={value} onChange={(event) => onChange(event.target.value)} />
    </div>
  )
}

function TextField({ label, value, onChange }: { label: string; value: string; onChange: (value: string) => void }) {
  const id = label.toLowerCase().replaceAll(' ', '-')
  return (
    <div className="grid gap-2">
      <Label htmlFor={id}>{label}</Label>
      <Input id={id} value={value} onChange={(event) => onChange(event.target.value)} />
    </div>
  )
}

function BooleanField({
  label,
  checked,
  onChange,
}: {
  label: string
  checked: boolean
  onChange: (checked: boolean) => void
}) {
  return (
    <label className="flex items-center gap-2 text-body-medium">
      <Checkbox checked={checked} onCheckedChange={(value) => onChange(value === true)} />
      {label}
    </label>
  )
}
