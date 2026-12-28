export type ExaminationKind = 'qualification' | 'defense'

export type ReviewStatus = 'draft' | 'confirmed' | 'rejected'

export interface ExaminationSchedule {
  examination_schedule_id: string
  enrollment: string
  kind: ExaminationKind
  scheduled_at: string
  location: string
  title: string
  review_status: ReviewStatus
  rejection_reason: string | null
  created_at: string
}

export interface BoardMember {
  name: string
  institution: string
  is_external: boolean
  has_doctorate: boolean
}

export interface ExaminingBoard {
  examining_board_id: string
  enrollment: string
  kind: ExaminationKind
  chair_advisor_id: string
  members: BoardMember[]
  has_co_advisor: boolean
  created_at: string
  review_status: ReviewStatus
  rejection_reason: string | null
}

export interface ExaminationResult {
  defense_record_id: string
  enrollment: string
  examining_board_id: string
  scheduled_date: string
  result: 'approved' | 'not_approved'
  recorded_at: string
  kind: ExaminationKind
}

export interface FinalVersion {
  final_version_id: string
  enrollment: string
  delivered_at: string
  proof_path: string
  status: string
}

export type ExaminationSummaryStatus = 'not_started' | 'pending' | 'completed'

export interface ExaminationSummary {
  kind: ExaminationKind
  status: ExaminationSummaryStatus
  schedules: ExaminationSchedule[]
  boards: ExaminingBoard[]
  results: ExaminationResult[]
  latest_schedule: ExaminationSchedule | null
  latest_result: ExaminationResult | null
  final_version: FinalVersion | null
  pending_actions: string[]
}

export interface StudentExaminationSummary {
  enrollment: string
  examinations: ExaminationSummary[]
}

export interface EligibilityResult {
  enrollment: string
  kind: ExaminationKind
  eligible: boolean
  conditions: Record<string, unknown>
  condition_items?: EligibilityConditionItem[]
}

export interface EligibilityConditionItem {
  requirement_id: string
  requirement_type: string
  normative_instruction_code: string | null | undefined
  status: 'fulfilled' | 'pending' | 'not_applicable'
  fulfilled: boolean
}

export interface BoardValidationResult {
  is_valid: boolean
  messages: string[]
}
