export interface Venue {
    venue_id: string;
    name: string;
    kind: string;
    issn: string;
    observation: string;
    assessments: Record<string, string | number>;
}

export interface Production {
    id: string;
    student_id: string;
    title: string;
    year: number;
    venue_id: string;
    proof_path: string;
    observation: string;
    assessments: Record<string, string | number>;
    status: string;
    justification?: string;
}

export interface RegisterProductionPayload {
    student_id: string;
    title: string;
    year: number;
    venue_id: string;
    observation: string;
    production_assessments: Record<string, string | number>;
    proof: File;
}

export interface CreateVenuePayload {
    name: string;
    kind: string;
    issn: string;
    qualis: string;
    observation: string;
}

export interface UpdateVenuePayload {
    name: string;
    kind: string;
    issn: string;
    qualis: string;
    observation: string;
}

export interface DoiLookupResult {
    title: string | null;
    year: number | null;
    issn: string | null;
    venue_name: string | null;
    venue_id: string | null;
    production_assessments: Record<string, number>;
}

const API_BASE = "http://localhost:8000";

export async function listVenues(): Promise<Venue[]> {
    const response = await fetch(`${API_BASE}/venues`);
    if (!response.ok) throw new Error("Erro ao carregar lista de veículos.");
    return response.json();
}

export async function listQualisLevels(): Promise<string[]> {
    const response = await fetch(`${API_BASE}/qualis-levels`);
    if (!response.ok) throw new Error("Erro ao carregar níveis Qualis.");
    const body = await response.json() as { levels: string[] };
    return body.levels;
}

export async function registerProduction(data: RegisterProductionPayload): Promise<{ id: string }> {
    const form = new FormData();
    form.append("student_id", data.student_id);
    form.append("title", data.title);
    form.append("year", String(data.year));
    form.append("venue_id", data.venue_id);
    form.append("observation", data.observation);
    form.append("production_assessments", JSON.stringify(data.production_assessments));
    form.append("proof", data.proof);

    const response = await fetch(`${API_BASE}/productions`, {
        method: "POST",
        body: form,
    });

    if (!response.ok) {
        let msg = "Erro ao registrar produção.";
        try {
            const err = await response.json();
            if (err.detail) msg = err.detail;
        } catch (e) {
            console.debug("A resposta de erro não é um JSON válido.", e);
        }
        throw new Error(msg);
    }

    return response.json();
}

export async function createVenue(data: CreateVenuePayload): Promise<{ venue_id: string }> {
    const response = await fetch(`${API_BASE}/venues`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        let msg = "Erro ao cadastrar veículo.";
        try {
            const err = await response.json();
            if (err.detail) msg = err.detail;
        } catch (e) {
            console.debug("A resposta de erro não é um JSON válido.", e);
        }
        throw new Error(msg);
    }

    return response.json();
}

export async function updateVenue(
    venueId: string,
    data: UpdateVenuePayload,
): Promise<Venue> {
    const response = await fetch(`${API_BASE}/venues/${venueId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        let msg = "Erro ao atualizar veículo.";
        try {
            const err = await response.json();
            if (err.detail) msg = err.detail;
        } catch (e) {
            console.debug("A resposta de erro não é um JSON válido.", e);
        }
        throw new Error(msg);
    }

    return response.json();
}

export async function lookupByDoi(doi: string): Promise<DoiLookupResult> {
    const response = await fetch(`${API_BASE}/productions/lookup?doi=${encodeURIComponent(doi)}`);
    if (!response.ok) {
        let msg = "Erro ao buscar dados do DOI.";
        try {
            const err = await response.json();
            if (err.detail) msg = err.detail;
        } catch (e) {
            console.debug("A resposta de erro não é um JSON válido.", e);
        }
        throw new Error(msg);
    }
    return response.json();
}

export function proofFileUrl(productionId: string): string {
    return `${API_BASE}/productions/${productionId}/proof`;
}

export async function listMyProductions(studentId: string): Promise<Production[]> {
    const response = await fetch(`${API_BASE}/productions?student_id=${studentId}`);
    if (!response.ok) throw new Error("Erro ao carregar produções do aluno.");
    return response.json();
}

export async function listAdviseeProductions(studentId: string): Promise<Production[]> {
    return listMyProductions(studentId);
}
