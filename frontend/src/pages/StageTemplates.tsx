
import { StageTemplateManager } from '../features/work-plan/StageTemplateManager';

/**
 * Página de gerenciamento de templates de etapas (StageTemplates).
 *
 * O componente já inclui a listagem, criação, edição e desativação de
 * StageTemplates. Quando a UI evoluir, podemos inserir aqui também o
 * `TaskTemplateList` para o estágio selecionado.
 */
export default function StageTemplatesPage({ templateId }: { templateId: string }) {
  return (
    <div className="container mx-auto p-4">
      <StageTemplateManager templateId={templateId} />
    </div>
  );
}
