import React, { useCallback, useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import * as api from "./workPlanTemplateService";
import type { StageTemplate, WorkPlanTemplate } from "./workPlanTemplateTypes";
import { TaskTemplateList } from "./TaskTemplateList";

interface StageFormProps {
  initial?: Omit<StageTemplate, 'stage_template_id' | 'active'>;
  onSubmit: (data: Omit<StageTemplate, 'stage_template_id' | 'active'>) => Promise<void>;
  onCancel: () => void;
}

const StageForm: React.FC<StageFormProps> = ({ initial, onSubmit, onCancel }) => {
  const [title, setTitle] = useState(initial?.title ?? '');
  const [description, setDescription] = useState(initial?.description ?? '');
  const [defaultOrder, setDefaultOrder] = useState(initial?.default_order ?? 1);
  const [recommendedMonthOffset, setRecommendedMonthOffset] = useState<number | ''>(
    initial?.recommended_month_offset ?? ''
  );
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    await onSubmit({
      title,
      description,
      default_order: Number(defaultOrder),
      recommended_month_offset:
        recommendedMonthOffset === '' ? null : Number(recommendedMonthOffset),
    });
    setSubmitting(false);
  };

  return (
    <div className="fixed inset-0 bg-white/0 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-lg">
        <div className="p-6 border-b">
          <h3 className="text-lg font-semibold text-gray-800">
            {initial ? 'Editar atividade prevista' : 'Nova atividade prevista'}
          </h3>
          <p className="text-sm text-gray-500 mt-1">
            Uma atividade prevista representa uma fase do percurso acadêmico (ex: Qualificação, Defesa).
          </p>
        </div>
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Nome da atividade prevista <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={title}
              onChange={e => setTitle(e.target.value)}
              required
              placeholder="Ex: Qualificação, Defesa, Revisão sistemática..."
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
              rows={3}
              placeholder="Descreva o objetivo desta etapa..."
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
            />
          </div>
          <div className="flex gap-4">
            <div className="flex-1">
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
              <p className="text-xs text-gray-400 mt-1">Ordem em que aparece no plano</p>
            </div>
            <div className="flex-1">
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Mês sugerido (opcional)
              </label>
              <input
                type="number"
                min={1}
                value={recommendedMonthOffset}
                onChange={e =>
                  setRecommendedMonthOffset(e.target.value === '' ? '' : Number(e.target.value))
                }
                placeholder="Ex: 12"
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
              />
              <p className="text-xs text-gray-400 mt-1">Meses após o ingresso</p>
            </div>
          </div>
          <div className="flex gap-3 pt-2">
            <button
              type="submit"
              disabled={submitting}
            className="flex-1 rounded-lg bg-primary py-2 text-white transition hover:bg-primary/90 font-medium text-sm disabled:opacity-60"
            >
              {submitting ? 'Salvando...' : 'Salvar etapa'}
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
      </div>
    </div>
  );
};

interface StageTemplateManagerProps {
  templateId: string;
}

export const StageTemplateManager: React.FC<StageTemplateManagerProps> = ({ templateId }) => {
  const [stages, setStages] = useState<StageTemplate[]>([]);
  const [workPlanTemplates, setWorkPlanTemplates] = useState<WorkPlanTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editStage, setEditStage] = useState<StageTemplate | null>(null);
  const [expandedStage, setExpandedStage] = useState<string | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    setRefreshKey((k) => k + 1);
  }, []);

  useEffect(() => {
    let active = true;

    async function fetchStages() {
      try {
        setError(null);
        const templates = await api.getWorkPlanTemplates();
        const data = await api.getStageTemplates(false, templateId);
        if (active) {
          setWorkPlanTemplates(templates);
          setStages(data);
          setLoading(false);
        }
      } catch {
        if (active) {
          setError('Falha ao conectar com o servidor. O backend (FastAPI) está rodando na porta 8000?');
          setLoading(false);
        }
      }
    }

    void fetchStages();

    return () => {
      active = false;
    };
  }, [refreshKey, templateId]);

  const handleCreate = async (payload: Omit<StageTemplate, 'stage_template_id' | 'active'>) => {
    await api.createStageTemplate({ ...payload, work_plan_template_id: templateId });
    setShowForm(false);
    setLoading(true);
    refresh();
  };

  const handleUpdate = async (payload: Omit<StageTemplate, 'stage_template_id' | 'active'>) => {
    if (!editStage) return;
    await api.updateStageTemplate(editStage.stage_template_id, {
      ...payload,
      work_plan_template_id: editStage.work_plan_template_id ?? templateId,
    });
    setEditStage(null);
    setShowForm(false);
    setLoading(true);
    refresh();
  };

  const handleDeactivate = async (id: string) => {
    if (!window.confirm('Deseja desativar esta etapa? Ela não será mais copiada para novos planos.')) return;
    await api.deactivateStageTemplate(id);
    setLoading(true);
    refresh();
  };

  return (
    <section className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <p className="mb-2 text-sm text-primary">
            <Link to="/modelos-plano" className="hover:underline">← Trocar modelo</Link>
          </p>
          <h2 className="text-xl font-semibold text-gray-800">Estrutura do modelo de plano</h2>
          <p className="text-sm text-gray-500 mt-1">
            Edite as atividades previstas e tarefas que serão copiadas para novos planos de discentes.
          </p>
          <p className="mt-3 text-lg font-semibold text-primary">
            {workPlanTemplates.find((template) => template.work_plan_template_id === templateId)?.title || 'Modelo selecionado'}
          </p>
        </div>
        <div className="flex shrink-0 gap-2">
          <button
            disabled={!templateId}
            onClick={() => { setEditStage(null); setShowForm(true); }}
            className="rounded-lg bg-primary px-5 py-3 text-label-large font-semibold text-white transition hover:bg-primary/90 disabled:opacity-50"
          >
            + Nova atividade prevista
          </button>
        </div>
      </div>

      {/* Form modal */}
      {showForm && (
        <StageForm
          initial={editStage ?? undefined}
          onSubmit={editStage ? handleUpdate : handleCreate}
          onCancel={() => {
            setShowForm(false);
            setEditStage(null);
          }}
        />
      )}

      {/* Content */}
      {loading ? (
        <div className="flex items-center gap-2 text-gray-400 py-8 justify-center">
          <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24" fill="none">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z" />
          </svg>
          Carregando atividades previstas...
        </div>
      ) : error ? (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700 text-sm">
          ⚠️ {error}
        </div>
      ) : stages.length === 0 ? (
        <div className="bg-gray-50 border border-dashed border-gray-300 rounded-xl p-10 text-center">
          <p className="text-gray-500 font-medium">Nenhuma atividade prevista cadastrada ainda.</p>
          <p className="text-gray-400 text-sm mt-1">
            Clique em <strong>"+ Nova atividade prevista"</strong> para começar a montar a estrutura padrão do plano.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {stages
            .slice()
            .sort((a, b) => a.default_order - b.default_order)
            .map((stage, index) => {
              const isExpanded = expandedStage === stage.stage_template_id;
              return (
                <div
                  key={stage.stage_template_id}
                  className={`border rounded-xl overflow-hidden transition-all ${isExpanded ? 'border-primary/50 shadow-md' : 'border-gray-200 bg-white'}`}
                >
                  {/* Stage header */}
                  <div className={`flex items-center gap-4 px-5 py-4 ${isExpanded ? 'bg-primary/10' : 'bg-white'}`}>
                    {/* Order badge */}
                    <span className="flex-shrink-0 w-8 h-8 rounded-full bg-primary/10 text-primary flex items-center justify-center text-sm font-bold">
                      {index + 1}
                    </span>

                    {/* Info */}
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <p className="font-semibold text-gray-800 truncate">{stage.title}</p>
                        {!stage.active && (
                          <span className="text-xs bg-gray-100 text-gray-500 px-2 py-0.5 rounded-full">Inativa</span>
                        )}
                      </div>
                      {stage.description && (
                        <p className="text-sm text-gray-500 truncate">{stage.description}</p>
                      )}
                      {stage.recommended_month_offset && (
                        <p className="text-xs text-gray-400 mt-0.5">
                          📅 Mês sugerido: {stage.recommended_month_offset}º após o ingresso
                        </p>
                      )}
                    </div>

                    {/* Actions */}
                    <div className="flex items-center gap-2 flex-shrink-0">
                      <button
                        onClick={() => setExpandedStage(isExpanded ? null : stage.stage_template_id)}
                        className={`text-sm px-3 py-1.5 rounded-lg border transition font-medium ${
                          isExpanded
                            ? 'bg-primary text-white border-primary'
                            : 'bg-white text-primary border-primary hover:bg-primary/10'
                        }`}
                      >
                        {isExpanded ? '▲ Fechar tarefas' : '▼ Ver tarefas'}
                      </button>
                      <button
                        onClick={() => { setEditStage(stage); setShowForm(true); }}
                        className="text-sm px-3 py-1.5 rounded-lg border border-gray-300 bg-white text-gray-600 hover:bg-gray-50 transition"
                      >
                        Editar
                      </button>
                      {stage.active && (
                        <button
                          onClick={() => void handleDeactivate(stage.stage_template_id)}
                          className="text-sm px-3 py-1.5 rounded-lg border border-red-200 bg-white text-red-500 hover:bg-red-50 transition"
                        >
                          Desativar
                        </button>
                      )}
                    </div>
                  </div>

                  {/* Task list (expanded) */}
                  {isExpanded && (
                    <div className="border-t border-primary/20 bg-white px-5 py-4">
            <p className="text-sm text-gray-400 mb-3 uppercase tracking-wide font-semibold">
                        Tarefas desta atividade prevista — serão copiadas para o plano quando este modelo for escolhido
                      </p>
                      <TaskTemplateList stageTemplateId={stage.stage_template_id} />
                    </div>
                  )}
                </div>
              );
            })}
        </div>
      )}
    </section>
  );
};
