import { ArrowLeft } from 'lucide-react'
import { Link } from 'react-router-dom'

import DataTransferPanel from '@/components/DataTransferPanel'

interface DataTransferPageProps {
  actorId: string
}

export default function DataTransferPage({ actorId }: DataTransferPageProps) {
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
          <h1 className="text-headline-medium text-on-surface">Importar e exportar dados</h1>
          <p className="max-w-2xl text-body-large text-muted-foreground">
            Selecione os tópicos e as matrículas que devem fazer parte da transferência.
          </p>
        </div>
      </header>
      <DataTransferPanel actorId={actorId} />
    </main>
  )
}
