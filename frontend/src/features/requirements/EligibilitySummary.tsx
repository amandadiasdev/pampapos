import React, { useEffect, useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { getEventEligibility } from './checklistService';
import type { EligibilityResult } from './checklistTypes';

interface EligibilitySummaryProps {
  enrollment: string;
  event: string;
  title: string;
}

export const EligibilitySummary: React.FC<EligibilitySummaryProps> = ({ enrollment, event, title }) => {
  const [result, setResult] = useState<EligibilityResult | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getEventEligibility(enrollment, event)
      .then(setResult)
      .finally(() => setLoading(false));
  }, [enrollment, event]);

  if (loading || !result) return <div>Carregando...</div>;

  return (
    <Card className="mb-4">
      <CardHeader>
        <CardTitle>{title}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex items-center justify-between mb-4">
          <span className="font-semibold text-slate-700">Status de Elegibilidade:</span>
          <Badge variant={result.is_eligible ? 'default' : 'destructive'}>
            {result.is_eligible ? 'Elegível' : 'Não elegível'}
          </Badge>
        </div>
      </CardContent>
    </Card>
  );
};
