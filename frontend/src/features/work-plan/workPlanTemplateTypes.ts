export interface WorkPlanTemplate {
  work_plan_template_id: string;
  title: string;
  description: string;
  active: boolean;
}

export interface StageTemplate {
  stage_template_id: string;
  title: string;
  description: string;
  default_order: number;
  recommended_month_offset?: number | null;
  active: boolean;
  work_plan_template_id?: string | null;
}

export interface TaskTemplate {
  task_template_id: string;
  stage_template_id: string;
  title: string;
  description: string;
  default_order: number;
  active: boolean;
}
