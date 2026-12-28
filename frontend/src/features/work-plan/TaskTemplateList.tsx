import React, { useCallback, useEffect, useState } from 'react';
import type { TaskTemplate } from './workPlanTemplateTypes';
import * as api from './workPlanTemplateService';
import { TaskTemplateForm } from './TaskTemplateForm';

interface Props {
  stageTemplateId: string;
}

export const TaskTemplateList: React.FC<Props> = ({ stageTemplateId }) => {
  const [tasks, setTasks] = useState<TaskTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editTask, setEditTask] = useState<TaskTemplate | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);

  const refresh = useCallback(() => {
    setRefreshKey((k) => k + 1);
  }, []);

  useEffect(() => {
    let active = true;

    async function fetchTasks() {
      const data = await api.getTaskTemplates(stageTemplateId);
      if (active) {
        setTasks(data);
        setLoading(false);
      }
    }

    void fetchTasks();

    return () => {
      active = false;
    };
  }, [stageTemplateId, refreshKey]);

  const handleCreate = async (payload: Omit<TaskTemplate, 'task_template_id' | 'stage_template_id' | 'active'>) => {
    await api.createTaskTemplate(stageTemplateId, payload);
    setShowForm(false);
    setLoading(true);
    refresh();
  };

  const handleUpdate = async (payload: Omit<TaskTemplate, 'task_template_id' | 'stage_template_id' | 'active'>) => {
    if (!editTask) return;
    await api.updateTaskTemplate(editTask.task_template_id, payload);
    setEditTask(null);
    setShowForm(false);
    setLoading(true);
    refresh();
  };

  const handleDeactivate = async (id: string) => {
    if (!window.confirm('Deseja desativar esta tarefa? Ela não será mais copiada para novos planos.')) return;
    await api.deactivateTaskTemplate(id);
    setLoading(true);
    refresh();
  };

  return (
    <div className="space-y-3">
      {/* Task form modal */}
      {(showForm || editTask) && (
        <div className="fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center p-4 z-50">
          <div className="bg-white p-6 rounded-xl shadow-2xl max-w-lg w-full">
            <h3 className="text-lg font-semibold text-gray-800 mb-1">
              {editTask ? 'Editar tarefa' : 'Nova tarefa'}
            </h3>
            <p className="text-sm text-gray-500 mb-4">
              Esta tarefa aparecerá na atividade prevista do discente assim que o plano for criado.
            </p>
            <TaskTemplateForm
              initialData={editTask || undefined}
              onSubmit={editTask ? handleUpdate : handleCreate}
              onCancel={() => { setShowForm(false); setEditTask(null); }}
            />
          </div>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-gray-400 py-2">Carregando tarefas...</p>
      ) : tasks.length === 0 ? (
        <div className="bg-gray-50 border border-dashed border-gray-300 rounded-lg p-5 text-center">
          <p className="text-sm text-gray-500">Nenhuma tarefa cadastrada nesta atividade prevista.</p>
          <p className="text-xs text-gray-400 mt-1">Clique em "+ Adicionar tarefa" para começar.</p>
        </div>
      ) : (
        <div className="space-y-2">
          {tasks
            .slice()
            .sort((a, b) => a.default_order - b.default_order)
            .map((task, index) => (
              <div
                key={task.task_template_id}
                className="flex items-center gap-3 bg-gray-50 border border-gray-200 rounded-lg px-4 py-3"
              >
                <span className="text-xs font-bold text-gray-400 w-4 shrink-0">{index + 1}</span>
                <div className="flex-1 min-w-0">
                  <p className={`text-sm font-medium ${!task.active ? 'text-gray-400 line-through' : 'text-gray-700'}`}>
                    {task.title}
                  </p>
                  {task.description && (
                    <p className="text-xs text-gray-400 truncate">{task.description}</p>
                  )}
                </div>
                {!task.active && (
                  <span className="text-xs bg-gray-200 text-gray-500 px-2 py-0.5 rounded-full shrink-0">Inativa</span>
                )}
                <div className="flex gap-2 shrink-0">
                  <button
                    onClick={() => setEditTask(task)}
                    className="text-xs text-primary hover:underline"
                  >
                    Editar
                  </button>
                  {task.active && (
                    <button
                      onClick={() => void handleDeactivate(task.task_template_id)}
                      className="text-xs text-red-500 hover:underline"
                    >
                      Desativar
                    </button>
                  )}
                </div>
              </div>
            ))}
        </div>
      )}

      {/* Add task button */}
      <button
        onClick={() => setShowForm(true)}
        className="mt-2 w-full rounded-lg border border-primary bg-primary/10 px-4 py-2 text-sm font-medium text-primary transition hover:bg-primary/20"
      >
        + Adicionar tarefa
      </button>
    </div>
  );
};
