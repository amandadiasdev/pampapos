import type { ReactNode } from 'react'
import { Download } from 'lucide-react'

import { Card } from '@/components/ui/card'

const TOTAL_STUDENTS = 42
const AT_RISK_STUDENTS = 6

const SITUATION_ROWS = [
  { label: 'Regular', value: 24, color: '#006D3F' },
  { label: 'Em prorrogação', value: 5, color: '#855400' },
  { label: 'Em risco', value: 6, color: '#BA1A1A' },
  { label: 'Qualificado', value: 4, color: '#315CAA' },
  { label: 'Em fase de defesa', value: 3, color: '#5B21B6' },
]

const ADVISOR_ROWS = [
  { advisor: 'Dr. Carlos Pereira', value: 12 },
  { advisor: 'Dra. Ana Lima', value: 10 },
  { advisor: 'Prof. Dr. Marcos Vieira', value: 8 },
  { advisor: 'Dra. Helena Costa', value: 7 },
]

const ATTENTION_ROWS = [
  ['2022010001', 'Maria Aparecida Silva', 'Mestrado', 'Proficiência pendente'],
  ['2021020002', 'João Paulo Oliveira', 'Doutorado', 'Produção mínima não atingida'],
  ['2020030004', 'Roberto Alves Costa', 'Doutorado', 'Checklist incompleto'],
]

export default function CoordinationReports() {
  return (
    <main className="w-full space-y-5">
      <h1 className="text-base font-semibold text-[#1B1B1F]">Relatórios gerenciais</h1>

      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <StatCard label="Total discentes" value={TOTAL_STUDENTS} color="#315CAA" />
        <StatCard label="Em risco" value={AT_RISK_STUDENTS} color="#BA1A1A" />
        <StatCard label="Tempo médio - Mestrado" value="26" sub="meses" color="#315CAA" />
        <StatCard label="Concluídos (2026)" value={3} color="#006D3F" />
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card className="border border-[#E9E7EC] bg-white p-4">
          <SectionHeader title="Discentes por situação" />
          <div className="space-y-2.5">
            {SITUATION_ROWS.map((row) => (
              <ProgressLine key={row.label} label={row.label} value={row.value} max={TOTAL_STUDENTS} color={row.color} />
            ))}
          </div>
        </Card>

        <Card className="border border-[#E9E7EC] bg-white p-4">
          <SectionHeader title="Discentes por orientador" />
          <div className="space-y-2.5">
            {ADVISOR_ROWS.map((row) => (
              <ProgressLine key={row.advisor} label={row.advisor} value={row.value} max={12} color="#315CAA" />
            ))}
          </div>
        </Card>
      </div>

      <Card className="border border-[#E9E7EC] bg-white p-4">
        <SectionHeader
          title="Discentes que precisam de atenção"
          subtitle="Revisão acadêmica recomendada"
          action={<button type="button" className="inline-flex items-center gap-1 rounded border border-[#C5C6D0] px-2.5 py-1 text-xs font-medium text-[#1B1B1F] hover:bg-[#F5F3F7]"><Download size={13} /> Exportar</button>}
        />
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-[#E9E7EC] bg-[#FAF8FD]">
                {['Matrícula', 'Nome', 'Regime', 'Principal pendência'].map((header) => (
                  <th key={header} className="px-3 py-2.5 text-left text-xs font-semibold text-[#44474F]">{header}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {ATTENTION_ROWS.map((row) => (
                <tr key={row[0]} className="border-b border-[#F5F3F7] last:border-0 hover:bg-[#FAF8FD]">
                  <td className="px-3 py-2.5 font-mono text-xs text-[#44474F]">{row[0]}</td>
                  <td className="px-3 py-2.5 text-[#1B1B1F]">{row[1]}</td>
                  <td className="px-3 py-2.5 text-[#1B1B1F]">{row[2]}</td>
                  <td className="px-3 py-2.5 text-xs text-[#44474F]">{row[3]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </main>
  )
}

function StatCard({ label, value, sub, color }: { label: string; value: string | number; sub?: string; color: string }) {
  return (
    <Card className="border border-[#E9E7EC] bg-white p-4">
      <p className="mb-1 text-xs text-[#44474F]">{label}</p>
      <p className="text-2xl font-bold" style={{ color }}>{value}</p>
      {sub && <p className="mt-1 text-xs text-[#44474F]">{sub}</p>}
    </Card>
  )
}

function SectionHeader({ title, subtitle, action }: { title: string; subtitle?: string; action?: ReactNode }) {
  return (
    <div className="mb-4 flex items-start justify-between">
      <div>
        <h2 className="text-sm font-semibold text-[#1B1B1F]">{title}</h2>
        {subtitle && <p className="mt-0.5 text-xs text-[#44474F]">{subtitle}</p>}
      </div>
      {action}
    </div>
  )
}

function ProgressLine({ label, value, max, color }: { label: string; value: number; max: number; color: string }) {
  const percent = Math.min(100, Math.round((value / max) * 100))
  return (
    <div>
      <div className="mb-1 flex justify-between text-xs">
        <span className="font-medium" style={{ color }}>{label}</span>
        <span className="text-[#44474F]">{value}</span>
      </div>
      <div className="flex items-center gap-2">
        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-[#E9E7EC]">
          <div className="h-full rounded-full" style={{ width: `${percent}%`, backgroundColor: color }} />
        </div>
        <span className="w-8 text-right text-xs text-[#44474F]">{percent}%</span>
      </div>
    </div>
  )
}
