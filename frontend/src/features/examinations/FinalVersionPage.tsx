import { useEffect, useState } from 'react'
import { CheckCircle2, XCircle } from 'lucide-react'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { confirmConclusion, createFinalVersion, fetchFinalVersion } from './examinationService'
import type { FinalVersion } from './examinationTypes'

interface Props {
  enrollment: string
  role: 'advisor' | 'coordinator' | 'student'
}

export default function FinalVersionPage({ enrollment, role }: Props) {
  const [finalVersion, setFinalVersion] = useState<FinalVersion | null>(null)
  const [proofPath, setProofPath] = useState('')
  const [success, setSuccess] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchFinalVersion(enrollment)
      .then(setFinalVersion)
      .catch(() => setFinalVersion(null))
  }, [enrollment])

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setSuccess(null)
    setError(null)
    try {
      const version = await createFinalVersion(enrollment, proofPath)
      setFinalVersion(version)
      setSuccess('Versão final registrada com sucesso.')
      setProofPath('')
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  async function handleConfirmConclusion() {
    setSuccess(null)
    setError(null)
    try {
      await confirmConclusion(enrollment)
      setSuccess('Conclusão confirmada com sucesso.')
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  return (
    <div className="space-y-4">
      {error && (
        <Alert variant="destructive">
          <XCircle size={16} />
          <AlertTitle>Atenção</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
      {success && (
        <Alert className="bg-success-bg text-success-foreground">
          <CheckCircle2 size={16} />
          <AlertTitle>Sucesso</AlertTitle>
          <AlertDescription>{success}</AlertDescription>
        </Alert>
      )}

      {finalVersion ? (
        <Card className="border border-[#E9E7EC] bg-white">
          <CardHeader className="p-4">
            <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Versão final</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 p-4 pt-0">
            <div className="flex items-center justify-between">
              <div className="space-y-1">
                <p className="text-body-medium font-mono">{finalVersion.proof_path}</p>
                <p className="text-body-small text-muted-foreground">
                  Entregue em {new Date(finalVersion.delivered_at).toLocaleDateString('pt-BR')}
                </p>
              </div>
              <Badge className="bg-success-bg text-success-foreground">Entregue</Badge>
            </div>
          </CardContent>
        </Card>
      ) : (
        <p className="text-body-medium text-muted-foreground">Versão final ainda não entregue.</p>
      )}

      {role === 'coordinator' && !finalVersion && (
        <Card className="border border-[#E9E7EC] bg-white">
          <CardHeader className="p-4">
            <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Registrar entrega da versão final</CardTitle>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-1">
                <label className="text-label-medium">Caminho do arquivo</label>
                <input
                  className="w-full rounded-md border border-[#C5C6D0] bg-white px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/20"
                  value={proofPath}
                  onChange={(e) => setProofPath(e.target.value)}
                  placeholder="Ex: comprovantes/2026000001/versao-final.pdf"
                  required
                />
              </div>
              <Button type="submit" disabled={!proofPath}>
                Registrar entrega
              </Button>
            </form>
          </CardContent>
        </Card>
      )}

      {role === 'coordinator' && finalVersion && (
        <Card className="border border-[#E9E7EC] bg-white">
          <CardHeader className="p-4">
            <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Conclusão</CardTitle>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <Button type="button" onClick={handleConfirmConclusion}>
              Confirmar conclusão
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
