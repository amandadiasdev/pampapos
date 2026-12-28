import { useState } from 'react'
import { Download, Upload } from 'lucide-react'

import FileDropzone from '@/components/FileDropzone'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  confirmDataImport,
  DATA_TOPICS,
  exportData,
  previewDataImport,
  type DataTopic,
  type ExportFormat,
  type ImportPreview,
} from '@/services/dataTransfer'

interface DataTransferPanelProps {
  actorId: string
}

export default function DataTransferPanel({ actorId }: DataTransferPanelProps) {
  const [selectedTopics, setSelectedTopics] = useState<DataTopic[]>([])
  const [allStudents, setAllStudents] = useState(true)
  const [enrollmentText, setEnrollmentText] = useState('')
  const [importFile, setImportFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<ImportPreview | null>(null)
  const [isWorking, setIsWorking] = useState(false)
  const [message, setMessage] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  function toggleTopic(topic: DataTopic, checked: boolean) {
    setSelectedTopics((current) => checked ? [...current, topic] : current.filter((item) => item !== topic))
    setPreview(null)
  }

  function selectedEnrollments(): string[] | null {
    if (allStudents) return null
    return enrollmentText.split(',').map((value) => value.trim()).filter(Boolean)
  }

  async function handleExport(format: ExportFormat) {
    setIsWorking(true)
    setError(null)
    setMessage(null)
    try {
      await exportData(format, selectedTopics, selectedEnrollments(), actorId)
      setMessage('Arquivo de exportação gerado.')
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Erro ao exportar dados.')
    } finally {
      setIsWorking(false)
    }
  }

  async function handlePreview() {
    if (!importFile) return
    setIsWorking(true)
    setError(null)
    setMessage(null)
    try {
      setPreview(await previewDataImport(importFile, selectedTopics, actorId))
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Erro ao analisar a importação.')
    } finally {
      setIsWorking(false)
    }
  }

  async function handleImport() {
    if (!importFile || !preview?.can_import) return
    setIsWorking(true)
    setError(null)
    try {
      const imported = await confirmDataImport(importFile, selectedTopics, actorId)
      setMessage(`${imported} registro(s) importado(s).`)
      setPreview(null)
      setImportFile(null)
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : 'Erro ao importar dados.')
    } finally {
      setIsWorking(false)
    }
  }

  const hasTopics = selectedTopics.length > 0
  const hasEnrollmentScope = allStudents || selectedEnrollments()?.length !== 0

  return (
    <Card>
      <CardHeader className="p-4">
        <CardTitle className="text-title-large">Dados da transferência</CardTitle>
        <CardDescription className="text-body-medium">Escolha o conteúdo antes de exportar ou importar.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-8 p-6 pt-0">
          <Alert>
            <AlertTitle>Somente registros</AlertTitle>
            <AlertDescription>
              Comprovantes e documentos anexados não são incluídos. Caminhos de arquivos podem não existir em outra instalação.
            </AlertDescription>
          </Alert>

          {error && <Alert variant="destructive"><AlertDescription>{error}</AlertDescription></Alert>}
          {message && <Alert><AlertDescription>{message}</AlertDescription></Alert>}

          <fieldset className="space-y-3">
            <legend className="text-title-small">Tópicos</legend>
            <div className="grid gap-3 md:grid-cols-2">
              {DATA_TOPICS.map(([value, label]) => (
                <label key={value} className="flex min-h-14 cursor-pointer items-center gap-3 rounded-md bg-surface-container-low px-4 text-body-large hover:bg-surface-container">
                  <Checkbox
                    checked={selectedTopics.includes(value)}
                    onCheckedChange={(checked) => toggleTopic(value, checked === true)}
                  />
                  {label}
                </label>
              ))}
            </div>
          </fieldset>

          <div className="space-y-3">
            <label className="flex items-center gap-2 text-body-medium">
              <Checkbox checked={allStudents} onCheckedChange={(checked) => setAllStudents(checked === true)} />
              Todos os discentes
            </label>
            {!allStudents && (
              <div className="space-y-2">
                <Label htmlFor="transfer-enrollments">Matrículas separadas por vírgulas</Label>
                <Input
                  id="transfer-enrollments"
                  value={enrollmentText}
                  onChange={(event) => setEnrollmentText(event.target.value)}
                  placeholder="2026000001, 2026000002"
                />
              </div>
            )}
          </div>

          <div className="space-y-4">
            <section className="space-y-5 rounded-md bg-muted p-6">
              <div>
                <h3 className="text-title-large">Exportar</h3>
                <p className="text-body-medium text-muted-foreground">JSON para reimportação ou ZIP com CSVs para consulta.</p>
              </div>
              <div className="flex flex-wrap gap-2">
                <Button disabled={!hasTopics || !hasEnrollmentScope || isWorking} onClick={() => void handleExport('json')}>
                  <Download /> Exportar JSON
                </Button>
                <Button variant="outline" disabled={!hasTopics || !hasEnrollmentScope || isWorking} onClick={() => void handleExport('csv')}>
                  <Download /> Exportar CSV
                </Button>
              </div>
            </section>

            <section className="space-y-5 rounded-md bg-muted p-6">
              <div>
                <h3 className="text-title-large">Importar</h3>
                <p className="text-body-medium text-muted-foreground">Aceita JSON exportado pelo PampaPós, com limite de 10 MiB.</p>
              </div>
              <FileDropzone file={importFile} accept="application/json,.json" onFileSelect={(file) => { setImportFile(file); setPreview(null) }} />
              <Button variant="outline" disabled={!hasTopics || !importFile || isWorking} onClick={() => void handlePreview()}>
                <Upload /> Analisar importação
              </Button>

              {preview && (
                <div className="space-y-3" aria-live="polite">
                  {Object.entries(preview.topics).map(([topic, counts]) => (
                    <div key={topic} className="rounded-sm bg-card p-3 text-body-small">
                      <p className="font-medium">{DATA_TOPICS.find(([value]) => value === topic)?.[1] ?? topic}</p>
                      <p>{counts.created} novo(s), {counts.updated} atualizado(s), {counts.unchanged} inalterado(s), {counts.invalid} inválido(s)</p>
                      {counts.warnings > 0 && <p className="text-warning-foreground">{counts.warnings} aviso(s) sobre arquivos externos.</p>}
                    </div>
                  ))}
                  <Button disabled={!preview.can_import || isWorking} onClick={() => void handleImport()}>
                    Confirmar mesclagem de {preview.total_changes} registro(s)
                  </Button>
                </div>
              )}
            </section>
          </div>
      </CardContent>
    </Card>
  )
}
