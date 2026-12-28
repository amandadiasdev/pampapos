export interface ProgressUpdate {
    progress_update_id: string;
    task_id: string;
    student_id: string;
    text: string;
    submitted_at: string;
    review_status: 'pending_review' | 'reviewed' | 'changes_requested';
    advisor_note: string;
    reviewed_at: string | null;
}

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export async function submitProgressUpdate(taskId: string, studentId: string, text: string): Promise<ProgressUpdate> {
    const response = await fetch(`${API_BASE}/tasks/${taskId}/progress-updates`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ student_id: studentId, text })
    });
    if (!response.ok) throw new Error('Falha ao enviar atualização');
    return response.json();
}

export async function listUpdatesForTask(taskId: string): Promise<ProgressUpdate[]> {
    const response = await fetch(`${API_BASE}/tasks/${taskId}/progress-updates`);
    if (!response.ok) throw new Error('Falha ao carregar atualizações da tarefa');
    return response.json();
}

export async function listUpdatesForStudent(studentId: string): Promise<ProgressUpdate[]> {
    const response = await fetch(`${API_BASE}/students/${studentId}/progress-updates`);
    if (!response.ok) throw new Error('Falha ao carregar histórico do estudante');
    return response.json();
}

export async function reviewProgressUpdate(
    updateId: string,
    reviewStatus: 'pending_review' | 'reviewed' | 'changes_requested',
    advisorNote: string
): Promise<ProgressUpdate> {
    const response = await fetch(`${API_BASE}/progress-updates/${updateId}/review`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ review_status: reviewStatus, advisor_note: advisorNote })
    });
    if (!response.ok) throw new Error('Falha ao registrar revisão');
    return response.json();
}

export async function updateProgressUpdate(updateId: string, text: string): Promise<ProgressUpdate> {
    const response = await fetch(`${API_BASE}/progress-updates/${updateId}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
    });
    if (!response.ok) throw new Error('Falha ao editar atualização');
    return response.json();
}

export async function deleteProgressUpdate(updateId: string): Promise<void> {
    const response = await fetch(`${API_BASE}/progress-updates/${updateId}`, {
        method: 'DELETE',
    });
    if (!response.ok) throw new Error('Falha ao excluir atualização');
}
