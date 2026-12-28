// src/components/templates/TaskTemplateList.tsx
import React, { useCallback, useEffect, useState } from "react";
import { getTaskTemplates, deactivateTaskTemplate, createTaskTemplate } from "../../features/work-plan/workPlanTemplateService";
import type { TaskTemplate } from "../../features/work-plan/workPlanTemplateTypes";
import { TaskTemplateForm } from "../../features/work-plan/TaskTemplateForm";

import { Table, TableHeader, TableRow, TableHead, TableBody, TableCell, Button, Dialog, DialogTrigger, DialogContent, DialogHeader, DialogTitle } from "../ui";


interface Props {
  /** Stage ID for which to load tasks */
  stageId: string;
  /** Optional callback after changes */
  onRefresh?: () => void;
}

export const TaskTemplateList: React.FC<Props> = ({ stageId, onRefresh }) => {
  const [tasks, setTasks] = useState<TaskTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  const refresh = useCallback(() => {
    setRefreshKey((k) => k + 1);
  }, []);

  useEffect(() => {
    let active = true;

    async function load() {
      const data = await getTaskTemplates(stageId);
      if (active) {
        setTasks(data);
        setLoading(false);
      }
    }

    void load();

    return () => {
      active = false;
    };
  }, [stageId, refreshKey]);

  const handleDeactivate = async (id: string) => {
    await deactivateTaskTemplate(id);
    setLoading(true);
    refresh();
    if (onRefresh) {
      onRefresh();
    }
  };

  return (
    <div className="space-y-4 mt-8">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-medium text-primary">Tarefas da Etapa</h3>
        <Dialog open={showForm} onOpenChange={setShowForm}>
          <DialogTrigger asChild>
            <Button>+ Nova Tarefa</Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
                <DialogTitle>Criar Tarefa</DialogTitle>
              </DialogHeader>
              <TaskTemplateForm
                onSubmit={async (payload: Omit<TaskTemplate, 'task_template_id' | 'stage_template_id' | 'active'>) => {
                  await createTaskTemplate(stageId, payload);
                  setLoading(true);
                  refresh();
                }}
                onCancel={() => setShowForm(false)}
              />
          </DialogContent>
        </Dialog>
      </div>
      {loading ? (
        <p>Carregando...</p>
      ) : (
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Título</TableHead>
              <TableHead>Ordem</TableHead>
              <TableHead>Ativo</TableHead>
              <TableHead className="text-right">Ações</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {tasks.map((t) => (
              <TableRow key={t.task_template_id} className="cursor-pointer hover:bg-muted/50">
                <TableCell>{t.title}</TableCell>
                <TableCell>{t.default_order}</TableCell>
                <TableCell>{t.active ? "Sim" : "Não"}</TableCell>
                <TableCell className="text-right">
                  {!t.active && (
                    <Button variant="outline" size="sm" onClick={(e) => { e.stopPropagation(); void handleDeactivate(t.task_template_id); }}>
                      Desativar
                    </Button>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </div>
  );
};
