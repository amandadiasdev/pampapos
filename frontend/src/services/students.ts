// Service for the student registration and academic situation slice (issue #10).
// Components never fetch directly; they call these functions (see frontend.md).

const API_BASE = 'http://localhost:8000'

interface FetchStudentsOptions {
  includeConcluded?: boolean
  situation?: string
}

export interface Student {
  enrollment: string
  name: string
  regime: string
  advisor_id: string
  co_advisor_ids: string[]
  special_course_names: string[]
  situation: string
}

/**
 * Retrieves the list of all registered students from the backend API.
 *
 * @returns A promise that resolves to an array of Student objects.
 */
export async function fetchStudents(
  actorRole?: string,
  actorId?: string,
  advisorId?: string,
  options: FetchStudentsOptions = {},
): Promise<Student[]> {
  const headers: Record<string, string> = {}
  if (actorRole) {
    headers['X-Actor-Role'] = actorRole
  }
  if (actorId) {
    headers['X-Actor-Id'] = actorId
  }

  const search = new URLSearchParams()
  if (advisorId) {
    search.append('advisor_id', advisorId)
  }
  if (options.includeConcluded) {
    search.append('include_concluded', 'true')
  }
  if (options.situation) {
    search.append('situation', options.situation)
  }
  const query = search.toString()
  const response = await fetch(`${API_BASE}/students${query ? `?${query}` : ''}`, {
    headers,
  })
  if (!response.ok) {
    throw new Error('Erro ao carregar a lista de discentes.')
  }
  return response.json()
}

/**
 * Registers a new student in the system via the backend API.
 *
 * @param enrollment The unique enrollment identifier of the student.
 * @param name The name of the student.
 * @param regime The admission regime of the student (e.g. "regular" or "special").
 * @returns A promise that resolves to the newly created Student object.
 */
export async function createStudent(
  enrollment: string,
  name: string,
  regime: string,
  advisorId: string,
  coAdvisorIds: string[],
  specialCourseNames: string[] = [],
): Promise<Student> {
  const response = await fetch(`${API_BASE}/students`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      enrollment,
      name,
      regime,
      advisor_id: advisorId,
      co_advisor_ids: coAdvisorIds,
      special_course_names: specialCourseNames,
    }),
  })

  if (!response.ok) {
    let message = 'Erro ao cadastrar discente.'
    try {
      const error = await response.json()
      if (error.detail) message = error.detail
    } catch {
      // Keep the default message if the response is not JSON.
    }
    throw new Error(message)
  }

  return response.json()
}

/**
 * Updates the academic situation of an existing student.
 *
 * @param enrollment The enrollment identifier of the student to update.
 * @param situation The new academic situation state (e.g. "in_extension").
 * @returns A promise that resolves to the updated Student object.
 */
export async function changeSituation(
  enrollment: string,
  situation: string,
): Promise<Student> {
  const response = await fetch(`${API_BASE}/students/${enrollment}/situation`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ situation }),
  })

  if (!response.ok) {
    let message = 'Erro ao atualizar situação do discente.'
    try {
      const error = await response.json()
      if (error.detail) message = error.detail
    } catch {
      // Keep the default message if the response is not JSON.
    }
    throw new Error(message)
  }

  return response.json()
}
