import { useParams } from 'react-router-dom';
import { EventChecklist } from '@/features/requirements/EventChecklist';

export default function Checklist() {
  const { enrollment } = useParams<{ enrollment: string }>();

  if (!enrollment) return null;

  return (
    <div className="space-y-8 p-6">
      <div>
        <h1 className="font-heading text-title-large text-foreground">
          Checklist de Integralização
        </h1>
        <p className="mt-2 text-body-medium text-muted-foreground">
          Estudante: {enrollment}
        </p>
      </div>

      <EventChecklist enrollment={enrollment} event="qualification" title="Qualificação" />
      <EventChecklist enrollment={enrollment} event="defense" title="Defesa" />
      <EventChecklist enrollment={enrollment} event="conclusion" title="Conclusão" />
    </div>
  );
}
