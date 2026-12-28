import { useCallback, useEffect, useState } from 'react'
import { ArrowLeft } from 'lucide-react'
import { Link } from 'react-router-dom'

import { Alert, AlertDescription } from '@/components/ui/alert'
import { Card } from '@/components/ui/card'
import NormativeInstructionForm from '@/features/requirements/NormativeInstructionForm'
import NormativeInstructionList from '@/features/requirements/NormativeInstructionList'
import RequirementForm from '@/features/requirements/RequirementForm'
import RequirementList from '@/features/requirements/RequirementList'
import {
  createNormativeInstruction,
  createRequirement,
  deactivateNormativeInstruction,
  deactivateRequirement,
  fetchNormativeInstructions,
  fetchRequirements,
  updateNormativeInstruction,
  updateRequirement,
  type NormativeInstruction,
  type NormativeInstructionPayload,
  type Requirement,
  type RequirementPayload,
} from '@/features/requirements/requirementsService'

export default function Normatives() {
  const [normativeInstructions, setNormativeInstructions] = useState<NormativeInstruction[]>([])
  const [requirements, setRequirements] = useState<Requirement[]>([])
  const [selectedNormativeInstruction, setSelectedNormativeInstruction] = useState<NormativeInstruction | null>(null)
  const [selectedRequirement, setSelectedRequirement] = useState<Requirement | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  const loadData = useCallback(async () => {
    try {
      const [loadedNormativeInstructions, loadedRequirements] = await Promise.all([
        fetchNormativeInstructions(),
        fetchRequirements(),
      ])
      setNormativeInstructions(loadedNormativeInstructions)
      setRequirements(loadedRequirements)
      setError(null)
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível carregar normativas.')
    }
  }, [])

  useEffect(() => {
    Promise.all([fetchNormativeInstructions(), fetchRequirements()])
      .then(([loadedNormativeInstructions, loadedRequirements]) => {
        setNormativeInstructions(loadedNormativeInstructions)
        setRequirements(loadedRequirements)
        setError(null)
      })
      .catch((caught: unknown) => {
        setError(caught instanceof Error ? caught.message : 'Não foi possível carregar normativas.')
      })
  }, [])

  async function submitNormativeInstruction(payload: NormativeInstructionPayload) {
    setIsSubmitting(true)
    try {
      if (selectedNormativeInstruction) {
        await updateNormativeInstruction(selectedNormativeInstruction.normative_instruction_id, payload)
      } else {
        await createNormativeInstruction(payload)
      }
      setSelectedNormativeInstruction(null)
      await loadData()
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível salvar a normativa.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function submitRequirement(payload: RequirementPayload) {
    setIsSubmitting(true)
    try {
      if (selectedRequirement) {
        await updateRequirement(selectedRequirement.requirement_id, payload)
      } else {
        await createRequirement(payload)
      }
      setSelectedRequirement(null)
      await loadData()
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Não foi possível salvar a exigência.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function deactivateNormative(normativeInstructionId: string) {
    await deactivateNormativeInstruction(normativeInstructionId)
    await loadData()
  }

  async function deactivateSelectedRequirement(requirementId: string) {
    await deactivateRequirement(requirementId)
    await loadData()
  }

  return (
    <main className="mx-auto w-full max-w-5xl space-y-8">
      <header className="space-y-4">
        <Link
          to="/configuracoes"
          className="inline-flex min-h-12 items-center gap-2 rounded-full px-4 text-label-large text-primary hover:bg-primary-container focus-visible:outline-none focus-visible:ring-3 focus-visible:ring-ring"
        >
          <ArrowLeft size={20} />
          Voltar para configurações
        </Link>
        <div className="space-y-2">
          <h1 className="text-headline-medium text-on-surface">Normativas e exigências</h1>
          <p className="max-w-3xl text-body-large text-muted-foreground">
            Cadastre instruções normativas e exigências configuráveis para os checklists acadêmicos.
          </p>
        </div>
      </header>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      <section className="grid gap-6 xl:grid-cols-2">
        <NormativeInstructionForm
          key={selectedNormativeInstruction?.normative_instruction_id || 'new-normative-instruction'}
          selected={selectedNormativeInstruction}
          isSubmitting={isSubmitting}
          onCancel={() => setSelectedNormativeInstruction(null)}
          onSubmit={submitNormativeInstruction}
        />
        {normativeInstructions.length > 0 ? (
          <RequirementForm
            key={selectedRequirement?.requirement_id || normativeInstructions[0].normative_instruction_id}
            normativeInstructions={normativeInstructions}
            selected={selectedRequirement}
            isSubmitting={isSubmitting}
            onCancel={() => setSelectedRequirement(null)}
            onSubmit={submitRequirement}
          />
        ) : (
          <Card className="border border-[#E9E7EC] bg-white p-4 text-muted-foreground">Cadastre uma normativa antes de criar exigências.</Card>
        )}
      </section>

      <section className="space-y-4">
        <h2 className="text-title-large text-on-surface">Instruções normativas cadastradas</h2>
        <NormativeInstructionList
          normativeInstructions={normativeInstructions}
          onDeactivate={deactivateNormative}
          onEdit={setSelectedNormativeInstruction}
        />
      </section>

      <section className="space-y-4">
        <h2 className="text-title-large text-on-surface">Exigências cadastradas</h2>
        <RequirementList
          requirements={requirements}
          normativeInstructions={normativeInstructions}
          onDeactivate={deactivateSelectedRequirement}
          onEdit={setSelectedRequirement}
        />
      </section>
    </main>
  )
}
