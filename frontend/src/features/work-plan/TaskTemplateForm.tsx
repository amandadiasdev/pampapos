import React, { useState } from 'react';
import type { TaskTemplate } from './workPlanTemplateTypes';

interface TaskTemplateFormProps {
  initialData?: Omit<TaskTemplate, 'task_template_id' | 'stage_template_id' | 'active'>;
  onSubmit: (data: Omit<TaskTemplate, 'task_template_id' | 'stage_template_id' | 'active'>) => Promise<void>;
  onCancel: () => void;
}

export const TaskTemplateForm: React.FC<TaskTemplateFormProps> = ({ initialData, onSubmit, onCancel }) => {
  const [title, setTitle] = useState(initialData?.title ?? '');
  const [description, setDescription] = useState(initialData?.description ?? '');
  const [defaultOrder, setDefaultOrder] = useState(initialData?.default_order ?? 1);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    await onSubmit({
      title,
      description,
      default_order: Number(defaultOrder),
    });
    setSubmitting(false);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Nome da tarefa <span className="text-red-500">*</span>
        </label>
        <input
          type="text"
          value={title}
          onChange={e => setTitle(e.target.value)}
          required
          placeholder="Ex: Definir comitê, Escrever proposta..."
          className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Descrição <span className="text-red-500">*</span>
        </label>
        <textarea
          value={description}
          onChange={e => setDescription(e.target.value)}
          required
          rows={2}
          placeholder="Descreva o que o discente deve fazer nesta tarefa..."
          className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Posição na sequência <span className="text-red-500">*</span>
        </label>
        <input
          type="number"
          min={1}
          value={defaultOrder}
          onChange={e => setDefaultOrder(Number(e.target.value))}
          required
          className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
        <p className="text-xs text-gray-400 mt-1">Ordem em que a tarefa aparece na atividade prevista</p>
      </div>
      <div className="flex gap-3 pt-1">
        <button
          type="submit"
          disabled={submitting}
          className="flex-1 rounded-lg bg-primary py-2 text-white transition hover:bg-primary/90 font-medium text-sm disabled:opacity-60"
        >
          {submitting ? 'Salvando...' : 'Salvar tarefa'}
        </button>
        <button
          type="button"
          onClick={onCancel}
          className="flex-1 bg-gray-100 text-gray-700 py-2 rounded-lg hover:bg-gray-200 transition font-medium text-sm"
        >
          Cancelar
        </button>
      </div>
    </form>
  );
};
