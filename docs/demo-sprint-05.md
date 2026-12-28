# Roteiro de demonstração da Sprint 05

## Objetivo

Demonstrar o PampaPós de ponta a ponta com dados seedados no Firebase: uma discente em dia, uma discente em risco e uma discente apta à defesa. O roteiro cobre cadastro acadêmico, plano de estudos, tarefas, atividade creditável, validação, checklist, exames, defesa, versão final e conclusão.

## Preparação

1. Configure o Firebase conforme `backend/README.md`.
2. Rode o seed de demonstração: `cd backend && uv run python scripts/seed_demo_data.py`.
3. Inicie a API: `cd backend && uv run uvicorn api.main:app --reload --port 8000`.
4. Inicie o frontend: `cd frontend && npm run dev`.

## Dados principais

| Papel                          | Identificador     | Uso na demonstração                                                       |
| ------------------------------ | ----------------- | ------------------------------------------------------------------------- |
| Discente regular apta à defesa | `2026000001`      | Plano, créditos, produção aceita, banca, defesa, versão final e conclusão |
| Discente especial              | `2026000002`      | Fluxo limitado, sem plano de estudos e sem prorrogação regular            |
| Discente em risco              | `2026000003`      | Dashboard do orientador, alerta de prazo e pendências                     |
| Discente em dia                | `2026000004`      | Comparação com discente em risco                                          |
| Orientadora Amanda             | `advisor-amanda`  | Acompanhamento de orientandas e exames                                    |
| Orientadora Rafaela            | `advisor-rafaela` | Fila priorizada de orientandas                                            |

## Fluxo 1: Coordenação

1. Entre como Coordenação.
2. Abra o dashboard e confirme os indicadores: discentes cadastrados, validações pendentes, exames pendentes, alertas e relatórios.
3. Abra `Discentes` e confirme que a discente `2026000001` está regular e vinculada à orientadora `advisor-amanda`.
4. Abra `Orientadores` e confirme as orientadoras seedadas.
5. Abra `Validar atividades` e valide a produção pendente quando quiser demonstrar a contagem oficial de créditos.
6. Abra `Exames` e mostre a consolidação de qualificação, defesa, banca, resultado, versão final e conclusão.

## Fluxo 2: Discente regular

1. Entre como discente usando a matrícula `2026000001`.
2. Abra o dashboard da discente e mostre plano, créditos, exames, alertas e atalhos.
3. Abra o plano de estudos e mostre componentes previstos, etapas e tarefas.
4. Informe uma tarefa como concluída para demonstrar o estado `reported_done`.
5. Abra o checklist de conclusão e mostre origem normativa, status e ação sugerida.
6. Abra atividades e mostre produção aceita e produção pendente.
7. Abra exames e mostre banca, defesa, resultado e versão final.

## Fluxo 3: Orientador

1. Entre como orientador.
2. Abra o dashboard e mostre a fila de orientandas priorizada.
3. Mostre a discente em risco `2026000003`, com motivo e ação sugerida.
4. Abra a página da orientanda e revise plano, checklist, exames e tarefas.
5. Feche ou reabra uma tarefa informada como concluída para demonstrar autorização por papel.

## Fluxo 4: Discente especial

1. Abra a discente `2026000002`.
2. Confirme que o sistema identifica o regime especial.
3. Mostre que plano de estudos, prorrogação e outros fluxos de discente regular não aparecem como prerrogativas válidas.

## Fluxo 5: Conclusão e egressa

1. Com a discente `2026000001`, confirme que créditos, proficiência, qualificação, produção válida, defesa aprovada e versão final estão presentes.
2. Pela Coordenação, confirme a conclusão.
3. Abra a listagem de egressas ou filtre discentes concluídas para mostrar que a discente passou para `concluded`.

## Verificação final

Rode os comandos antes da apresentação: `cd backend && uv run pytest`, `cd frontend && npm run lint` e `cd frontend && npm run build`.
