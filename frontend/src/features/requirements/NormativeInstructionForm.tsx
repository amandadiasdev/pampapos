import { useState } from 'react'

import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

import type { NormativeInstruction, NormativeInstructionPayload } from './requirementsService'

type NormativeInstructionFormProps = {
  selected: NormativeInstruction | null
  isSubmitting: boolean
  onCancel: () => void
  onSubmit: (payload: NormativeInstructionPayload) => Promise<void>
}

const EMPTY_FORM: NormativeInstructionPayload = {
  code: '',
  title: '',
  summary: '',
  effective_from: '',
}

function getInitialForm(selected: NormativeInstruction | null): NormativeInstructionPayload {
  if (!selected) {
    return EMPTY_FORM
  }
  return {
    code: selected.code,
    title: selected.title,
    summary: selected.summary,
    effective_from: selected.effective_from || '',
  }
}

export default function NormativeInstructionForm({
  selected,
  isSubmitting,
  onCancel,
  onSubmit,
}: NormativeInstructionFormProps) {
  const [form, setForm] = useState<NormativeInstructionPayload>(() => getInitialForm(selected))

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault()
    await onSubmit({ ...form, effective_from: form.effective_from || null })
    setForm(EMPTY_FORM)
  }

  return (
    <Card className="border border-[#E9E7EC] bg-white">
      <CardHeader className="p-4">
        <CardTitle className="text-sm font-semibold text-[#1B1B1F]">{selected ? 'Editar instrução normativa' : 'Cadastrar instrução normativa'}</CardTitle>
      </CardHeader>
      <CardContent className="p-4 pt-0">
        <form className="grid gap-4 md:grid-cols-2" onSubmit={handleSubmit}>
          <Field label="Código" value={form.code} onChange={(code) => setForm({ ...form, code })} />
          <Field
            label="Vigência"
            value={form.effective_from || ''}
            onChange={(effective_from) => setForm({ ...form, effective_from })}
            placeholder="Ex: 2026-1"
          />
          <div className="md:col-span-2">
            <Field label="Título" value={form.title} onChange={(title) => setForm({ ...form, title })} />
          </div>
          <div className="md:col-span-2">
            <Field label="Resumo" value={form.summary} onChange={(summary) => setForm({ ...form, summary })} />
          </div>
          <div className="flex gap-2 md:col-span-2">
            <Button type="submit" disabled={isSubmitting || !form.code.trim() || !form.title.trim()}>
              {selected ? 'Salvar normativa' : 'Cadastrar normativa'}
            </Button>
            {selected && (
              <Button type="button" variant="ghost" onClick={onCancel}>
                Cancelar
              </Button>
            )}
          </div>
        </form>
      </CardContent>
    </Card>
  )
}

function Field({
  label,
  value,
  onChange,
  placeholder,
}: {
  label: string
  value: string
  onChange: (value: string) => void
  placeholder?: string
}) {
  const id = label.toLowerCase().replaceAll(' ', '-')
  return (
    <div className="space-y-2">
      <Label htmlFor={id}>{label}</Label>
      <Input id={id} value={value} placeholder={placeholder} onChange={(event) => onChange(event.target.value)} className="text-sm" />
    </div>
  )
}
