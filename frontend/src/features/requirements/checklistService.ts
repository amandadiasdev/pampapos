import type { ChecklistItem, EligibilityResult } from './checklistTypes';
import { fetchStudents } from '@/services/students';
import type { Student } from '@/services/students';

const API_BASE = 'http://localhost:8000';

export async function getEventChecklist(enrollment: string, event: string, includeNotApplicable: boolean = false): Promise<ChecklistItem[]> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/checklists/${event}?include_not_applicable=${includeNotApplicable}`, {
    headers: { 'X-Actor-Role': 'coordination' }
  });
  if (!response.ok) throw new Error('Failed to fetch checklist');
  return response.json();
}

export async function getEventEligibility(enrollment: string, event: string): Promise<EligibilityResult> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/eligibilities/${event}`, {
    headers: { 'X-Actor-Role': 'coordination' }
  });
  if (!response.ok) throw new Error('Failed to fetch eligibility');
  return response.json();
}

export async function confirmConclusion(
  enrollment: string,
): Promise<{ message: string; registered_situation: string }> {
  const response = await fetch(`${API_BASE}/examinations/conclusion/confirm`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-Actor-Role': 'coordination'
    },
    body: JSON.stringify({ student_id: enrollment }),
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error((body as { detail?: string }).detail ?? 'Failed to confirm conclusion');
  }
  return response.json();
}

export async function getEgresses(): Promise<Student[]> {
  return fetchStudents('coordination', undefined, undefined, { situation: 'concluded' })
}
