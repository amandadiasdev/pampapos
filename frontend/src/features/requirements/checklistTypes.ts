export interface ChecklistItem {
  requirement_id: string;
  status: 'pending' | 'fulfilled' | 'not_applicable';
  normative_instruction_code: string;
}

export interface EligibilityResult {
  is_eligible: boolean;
  breakdown: ChecklistItem[];
}
