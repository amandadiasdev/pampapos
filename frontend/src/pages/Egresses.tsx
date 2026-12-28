import React, { useEffect, useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import type { Student } from '@/services/students';
import { fetchStudents } from '@/services/students';

export const Egresses: React.FC = () => {
  const [egresses, setEgresses] = useState<Student[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStudents('coordination', undefined, undefined, { situation: 'concluded' })
      .then(setEgresses)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="p-8">
      <Card>
        <CardHeader>
          <CardTitle>Egressos (Concluídos)</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p>Carregando...</p>
          ) : egresses.length === 0 ? (
            <p>Nenhum egresso encontrado.</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Matrícula</TableHead>
                  <TableHead>Nome</TableHead>
                  <TableHead>Regime</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {egresses.map((student) => (
                  <TableRow key={student.enrollment}>
                    <TableCell>{student.enrollment}</TableCell>
                    <TableCell>{student.name}</TableCell>
                    <TableCell>{student.regime}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
};
