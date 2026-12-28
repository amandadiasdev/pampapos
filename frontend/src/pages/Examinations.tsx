import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import ExaminationsPage from '@/features/examinations/ExaminationsPage'
import { fetchStudents, type Student } from '@/services/students'

interface Props {
  role: 'advisor' | 'coordinator' | 'student'
  fallbackEnrollment?: string
}

export default function Examinations({ role, fallbackEnrollment = '2026000001' }: Props) {
  const { enrollment } = useParams<{ enrollment: string }>()
  const [students, setStudents] = useState<Student[]>([])
  const [selectedEnrollment, setSelectedEnrollment] = useState(enrollment ?? fallbackEnrollment)

  useEffect(() => {
    if (role !== 'coordinator') return
    let active = true
    fetchStudents('coordinator')
      .then((records) => {
        if (!active) return
        setStudents(records)
        if (!records.some((student) => student.enrollment === selectedEnrollment) && records[0]) {
          setSelectedEnrollment(records[0].enrollment)
        }
      })
      .catch(() => undefined)
    return () => {
      active = false
    }
  }, [role, selectedEnrollment])

  const activeEnrollment = role === 'student' ? fallbackEnrollment : (enrollment ?? selectedEnrollment)
  const activeStudent = students.find((student) => student.enrollment === activeEnrollment)

  return (
    <div className="w-full space-y-4">
      <header>
        <h1 className="text-base font-semibold text-[#1B1B1F]">Exames</h1>
        <p className="text-xs text-[#44474F]">
          {role === 'coordinator'
            ? 'Coordenação: gerencie agendamentos, bancas e resultados de qualificação e defesa.'
            : 'Acompanhe o processo de qualificação e defesa.'}
        </p>
      </header>

      {role === 'coordinator' && (
        <div className="space-y-2 rounded-lg border border-[#E9E7EC] bg-white p-3">
          <label htmlFor="examination-student" className="text-label-medium">
            Discente
          </label>
          <select
            id="examination-student"
            className="w-full rounded-xs border border-input bg-background px-3 py-2 text-body-medium"
            value={activeEnrollment}
            onChange={(event) => setSelectedEnrollment(event.target.value)}
          >
            {students.map((student) => (
              <option key={student.enrollment} value={student.enrollment}>
                {student.name} · {student.enrollment}
              </option>
            ))}
          </select>
        </div>
      )}

      <ExaminationsPage
        enrollment={activeEnrollment}
        role={role}
        hasCoAdvisor={Boolean(activeStudent?.co_advisor_ids.length)}
      />
    </div>
  )
}
