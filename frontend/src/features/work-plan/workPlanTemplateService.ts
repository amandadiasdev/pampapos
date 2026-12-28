import type { StageTemplate, TaskTemplate, WorkPlanTemplate } from './workPlanTemplateTypes';

const API_BASE = 'http://localhost:8000';

export const getWorkPlanTemplates = async (includeInactive: boolean = false): Promise<WorkPlanTemplate[]> => {
  const response = await fetch(`${API_BASE}/work-plan-templates?include_inactive=${includeInactive}`);
  if (!response.ok) throw new Error('Failed to fetch WorkPlan templates');
  return response.json();
};

export const createWorkPlanTemplate = async (
  title: string,
  description: string,
): Promise<WorkPlanTemplate> => {
  const response = await fetch(`${API_BASE}/work-plan-templates`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, description }),
  });
  if (!response.ok) throw new Error('Failed to create WorkPlan template');
  return response.json();
};

/** StageTemplate API */
export const getStageTemplates = async (
  includeInactive: boolean = false,
  workPlanTemplateId?: string,
): Promise<StageTemplate[]> => {
  const templateFilter = workPlanTemplateId ? `&work_plan_template_id=${workPlanTemplateId}` : '';
  const response = await fetch(`${API_BASE}/stage-templates?include_inactive=${includeInactive}${templateFilter}`);
  if (!response.ok) throw new Error('Failed to fetch stage templates');
  return response.json();
};

export const createStageTemplate = async (payload: Omit<StageTemplate, 'stage_template_id' | 'active'>): Promise<StageTemplate> => {
  const response = await fetch(`${API_BASE}/stage-templates`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error('Failed to create stage template');
  return response.json();
};

export const updateStageTemplate = async (
  stageTemplateId: string,
  payload: Omit<StageTemplate, 'stage_template_id' | 'active'>
): Promise<StageTemplate> => {
  const response = await fetch(`${API_BASE}/stage-templates/${stageTemplateId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error('Failed to update stage template');
  return response.json();
};

export const deactivateStageTemplate = async (stageTemplateId: string): Promise<{ detail: string }> => {
  const response = await fetch(`${API_BASE}/stage-templates/${stageTemplateId}/deactivate`, {
    method: 'POST',
  });
  if (!response.ok) throw new Error('Failed to deactivate stage template');
  return response.json();
};

/** TaskTemplate API */
export const getTaskTemplates = async (
  stageTemplateId: string,
  includeInactive: boolean = false
): Promise<TaskTemplate[]> => {
  const response = await fetch(
    `${API_BASE}/stage-templates/${stageTemplateId}/task-templates?include_inactive=${includeInactive}`
  );
  if (!response.ok) throw new Error('Failed to fetch task templates');
  return response.json();
};

export const createTaskTemplate = async (
  stageTemplateId: string,
  payload: Omit<TaskTemplate, 'task_template_id' | 'stage_template_id' | 'active'>
): Promise<TaskTemplate> => {
  const response = await fetch(`${API_BASE}/stage-templates/${stageTemplateId}/task-templates`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error('Failed to create task template');
  return response.json();
};

export const updateTaskTemplate = async (
  taskTemplateId: string,
  payload: Omit<TaskTemplate, 'task_template_id' | 'stage_template_id' | 'active'>
): Promise<TaskTemplate> => {
  const response = await fetch(`${API_BASE}/task-templates/${taskTemplateId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error('Failed to update task template');
  return response.json();
};

export const deactivateTaskTemplate = async (taskTemplateId: string): Promise<{ detail: string }> => {
  const response = await fetch(`${API_BASE}/task-templates/${taskTemplateId}/deactivate`, {
    method: 'POST',
  });
  if (!response.ok) throw new Error('Failed to deactivate task template');
  return response.json();
};
