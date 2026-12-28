import React, { useEffect, useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { getEventChecklist } from './checklistService';
import type { ChecklistItem } from './checklistTypes';

interface EventChecklistProps {
  enrollment: string;
  event: string;
  title: string;
  includeNotApplicable?: boolean;
}

export const EventChecklist: React.FC<EventChecklistProps> = ({ enrollment, event, title, includeNotApplicable = false }) => {
  const [items, setItems] = useState<ChecklistItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getEventChecklist(enrollment, event, includeNotApplicable)
      .then(setItems)
      .finally(() => setLoading(false));
  }, [enrollment, event, includeNotApplicable]);

  if (loading) return <div>Carregando...</div>;

  return (
    <Card className="mb-4">
      <CardHeader>
        <CardTitle>{title}</CardTitle>
      </CardHeader>
      <CardContent>
        {items.length === 0 ? (
          <p>Nenhuma exigência encontrada.</p>
        ) : (
          <ul className="space-y-4">
            {items.map((item) => (
              <li key={item.requirement_id} className="flex flex-col gap-1 border-b pb-2 last:border-b-0">
                <div className="flex items-center justify-between">
                  <span className="font-medium text-sm text-slate-700">{item.requirement_id}</span>
                  <Badge variant={item.status === 'fulfilled' ? 'default' : item.status === 'not_applicable' ? 'secondary' : 'destructive'}>
                    {item.status === 'fulfilled' ? 'Cumprido' : item.status === 'not_applicable' ? 'Não aplicável' : 'Pendente'}
                  </Badge>
                </div>
                <div className="text-xs text-slate-500">
                  Normativa: {item.normative_instruction_code}
                </div>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
};
