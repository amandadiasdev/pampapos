const API_BASE = "http://localhost:8000";

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    throw new Error(`Request failed with status ${response.status}`);
  }
  const data = await response.json();
  return data as T;
}

// ---------- StageTemplate ----------
export interface StageTemplate {
  stage_template_id: string;
  title: string;
  description: string;
  default_order: number;
  recommended_month_offset?: number | null;
  active: boolean;
}

export const fetchStageTemplates = async (includeInactive = false): Promise<StageTemplate[]> => {
  return requestJson<StageTemplate[]>(`/stage-templates?include_inactive=${includeInactive}`);
};

export const createStageTemplate = async (
  payload: Omit<StageTemplate, "stage_template_id" | "active">
): Promise<StageTemplate> => {
  return requestJson<StageTemplate>("/stage-templates", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
};

export const updateStageTemplate = async (
  id: string,
  payload: Partial<Omit<StageTemplate, "stage_template_id">>
): Promise<StageTemplate> => {
  return requestJson<StageTemplate>(`/stage-templates/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
};

export const deactivateStageTemplate = async (id: string): Promise<void> => {
  await requestJson<{ detail: string }>(`/stage-templates/${id}/deactivate`, { method: "POST" });
};

// ---------- TaskTemplate ----------
export interface TaskTemplate {
  task_template_id: string;
  stage_template_id: string;
  title: string;
  description: string;
  default_order: number;
  active: boolean;
}

export const fetchTaskTemplates = async (
  stageId: string,
  includeInactive = false
): Promise<TaskTemplate[]> => {
  return requestJson<TaskTemplate[]>(`/stage-templates/${stageId}/task-templates?include_inactive=${includeInactive}`);
};

export const createTaskTemplate = async (
  stageId: string,
  payload: Omit<TaskTemplate, "task_template_id" | "stage_template_id" | "active">
): Promise<TaskTemplate> => {
  return requestJson<TaskTemplate>(`/stage-templates/${stageId}/task-templates`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
};

export const updateTaskTemplate = async (
  id: string,
  payload: Partial<Omit<TaskTemplate, "task_template_id" | "stage_template_id">>
): Promise<TaskTemplate> => {
  return requestJson<TaskTemplate>(`/task-templates/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
};

export const deactivateTaskTemplate = async (id: string): Promise<void> => {
  await requestJson<{ detail: string }>(`/task-templates/${id}/deactivate`, { method: "POST" });
};
