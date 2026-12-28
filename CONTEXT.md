# PampaPós

Domain glossary for PampaPós (Plataforma Acadêmica de Monitoramento da Pós-graduação), a system for continuously tracking graduate programs. This file maps canonical English code terms to the PT-BR terms shown in the UI. It is a glossary only: no implementation details. The current instance models a master's program; sets marked _configurable_ are defined per program.

## Language

### Actors

**Student** (UI: discente):
A person tracked through the program, identified by an Enrollment. A regular-regime Student owns a work plan, progress updates, and creditable activities; a special-regime Student takes isolated courses with limited prerogatives.
_Avoid_: aluno (UI synonym, code stays Student), user, account.

**Egress** (UI: egresso):
A Student whose AcademicSituation is `concluded`. Egress is a user-facing view of a concluded Student, not a separate entity.
_Avoid_: alumni record, former student entity.

**Enrollment** (UI: matrícula):
The unique identifier that binds a person to the program as a Student. Carries the StudentRegime.
_Avoid_: registration, id, account.

**StudentRegime** (UI: regime):
The admission regime a Student entered by: regular (passed the normal selection, full program bond, pursues the degree) or special (regime especial; takes isolated courses in the program, no advisor, no study plan, no full program bond). Determines which prerogatives and which AcademicSituation states apply.
_Avoid_: modality, type, category.

**Advisor** (UI: orientador):
A faculty member who registers a student's plan stages and tasks and tracks their advisees.
_Avoid_: supervisor, user, account.

**CoAdvisor** (UI: coorientador):
An optional secondary advising relation for a student. Same nature as an Advisor, secondary role.
_Avoid_: co-supervisor.

**Coordination** (UI: coordenação):
The program coordination that validates creditable activities and maintains program configuration (activity types, checklist requirements).
_Avoid_: admin, manager, user, account.

**Role** (UI: papel):
An authorization concept, separate from the actor entities, with values student, advisor, coordination. Aspects reason about Role to decide what an actor may do. One person may hold several roles at once (for example, a faculty member who is Advisor to some students and Coordination of the program).
_Avoid_: permission, user (a Role is not the person; the person is a Student, Advisor, or Coordination entity).

### Work Plan

**WorkPlan** (UI: plano de estudos):
A regular-regime Student's official study plan through the program, based on the PPGES "Plano de Estudos de Mestrado" form. One live WorkPlan per regular-regime Student; a deadline extension updates the same plan rather than creating a new one. Special-regime Students do not have a WorkPlan.
_Avoid_: roadmap, schedule.

**StageTemplate** (UI: modelo de marco do plano):
A reusable large work-plan milestone defined by Coordination for a program. A StageTemplate can seed a Stage in a student's WorkPlan, but later edits to the StageTemplate do not change existing Stages.
_Avoid_: milestone template, phase template.

**Stage** (UI: etapa, marco do plano):
A macro phase of a WorkPlan (bibliographic review, problem definition, development, experiments, writing, qualification, defense). A Stage can be created from a StageTemplate or added freely by an Advisor. Qualification and defense appear here as stages; the eligibility predicates that gate them are separate terms. Use Stage for large work-plan milestones; do not confuse it with defense-precondition records such as proficiency, progress seminar, and teaching internship.
_Avoid_: phase, step, milestone.

**TaskTemplate** (UI: modelo de tarefa):
A reusable suggested Task defined inside a StageTemplate. A TaskTemplate can seed a Task in a student's WorkPlan, but later edits to the TaskTemplate do not change existing Tasks.
_Avoid_: todo template, checklist template.

**Task** (UI: tarefa):
A concrete work item set by the Advisor within a Stage. A Task can be created from a TaskTemplate or added freely by an Advisor; after creation, it belongs only to that student's WorkPlan and can be edited or removed independently.
_Avoid_: todo, item, activity (an activity is a creditable activity, a different concept).

**TaskStatus** (UI: situação da tarefa):
The state of a Task: `pending` (pendente), `reported_done` (informada como concluída by the Student), or `closed` (fechada by the Advisor).
_Avoid_: done, completed.

**StageCompletion** (UI: conclusão do marco):
The calculated completion state of a Stage, derived from its Tasks. StageCompletion does not by itself satisfy a normative Requirement when that Requirement depends on an official academic fact.
_Avoid_: requirement fulfillment, approval.

**StageCompletionStatus** (UI: situação do marco):
The state of StageCompletion: `pending` (pendente), `awaiting_review` (aguardando fechamento do orientador), or `fulfilled` (cumprido). A Stage with no Tasks is pending; a Stage whose Tasks are all closed is fulfilled.
_Avoid_: TaskStatus, RequirementFulfillment.

**ProgressUpdate** (UI: atualização de progresso):
A record made by the Student against a Task, reporting advancement on that task.
_Avoid_: report, log, comment.

### Creditable Activities

**CreditableActivity** (UI: atividade creditável):
Any activity a Student performs that yields credit. Has a type, may require proof, and is subject to validation, eligibility, and a score.
_Avoid_: task (a Task is a work-plan item, not creditable), achievement.

**CreditableActivityType** (UI: tipo de atividade creditável):
A category of creditable activity registered by Coordination, carrying its score, limits, proof requirement, and an active flag. The set of types is _configurable_ per program.
_Avoid_: category, kind.

**Production** (UI: produção):
The bibliographic or technical subtype of CreditableActivity: a paper, software, patent, or similar artifact, published or submitted. Carries any number of relevance assessments and a free-text observation field for qualitative nuance no metric captures. Every Production is a CreditableActivity; not every CreditableActivity is a Production.
_Avoid_: publication, paper, output.

**Venue** (UI: veículo):
The event or journal where a Production appears, distinguished by a field for its kind (event or journal). Carries its own intrinsic relevance assessments (the venue's standing under each metric, for example its Qualis band).
_Avoid_: outlet, source, place.

**RelevanceMetric** (UI: métrica de relevância):
A named, described scale of importance, registered by Coordination, with its own set of possible levels. _Configurable_ per program; metrics can be added or removed. Each metric is anchored at one of two levels: venue-anchored or production-anchored.
_Avoid_: rank, ranking.

**Venue-anchored metric** (UI: métrica de veículo):
A RelevanceMetric whose value comes from the Venue, so every Production in that venue shares it (for example Qualis, H5, impact factor). Its value can change over time for the venue and is updated programmatically.
_Avoid_: -

**Production-anchored metric** (UI: métrica de produção):
A RelevanceMetric whose value is specific to an individual Production, not its venue (for example FWCI, the field-weighted citation impact of that single paper).
_Avoid_: -

**RelevanceLevel** (UI: nível de relevância):
A possible value within a RelevanceMetric (for example A2 within Qualis). The set of levels belongs to its metric and is _configurable_.
_Avoid_: tier, grade, Qualis (Qualis is one metric, not the level itself).

**RelevanceAssessment** (UI: avaliação de relevância):
A level under one RelevanceMetric. Venue-anchored assessments are held by the Venue and inherited by its Productions; production-anchored assessments are held by the Production. A Venue or Production carries one assessment per applicable metric. Qualitative nuance that no metric captures lives in the Production's observation field.
_Avoid_: evaluation, rating.

**Validation** (UI: validação):
The act by Coordination of accepting or rejecting a CreditableActivity.
_Avoid_: approval, review.

**Eligibility** (UI: elegibilidade):
The predicate that a CreditableActivity counts: within the course period, has proof, its type is active, and within the per-category limit.
_Avoid_: validity, qualification.

**Score** (UI: pontuação):
The credits a CreditableActivity yields, derived from its CreditableActivityType and relevance assessments.
_Avoid_: points, grade, weight.

### Credits

**Credit** (UI: crédito):
The unit of academic progress a Student accumulates toward integralization.
_Avoid_: point, unit.

**CreditSource** (UI: origem do crédito):
Where a Credit came from: a Course (discipline taken) or a Production. The set of sources is _configurable_ per program.
_Avoid_: origin, kind.

**Course** (UI: disciplina):
A curricular component a Student takes for credit, belonging to a CourseGroup.
_Avoid_: subject, class, discipline (use Course in code).

**CourseGroup** (UI: grupo curricular):
The area grouping a Course belongs to, over which per-group credit minimums apply. The current instance has Group I (Computing), Group II (Software Engineering), Group III, and Group IV; the set is _configurable_ per program.
_Avoid_: credit group, basic/specific/technological (superseded; see ADR 0001).

### Situation & Integralization

**AcademicSituation** (UI: situação acadêmica):
A Student's lifecycle state, exactly one at a time: `regular` (in course and within deadline), `in_extension` (em prorrogação), `concluded` (concluído), `dismissed` (desligado). A registered fact, not inferred. The available states depend on StudentRegime: a regular-regime Student can reach all four; a special-regime Student can only be `regular`, `concluded`, or `dismissed` (no extension track). The set is _configurable_ per program.
_Avoid_: status, `at_risk` (removed as too loose). Note: `regular` here is the lifecycle state, distinct from StudentRegime's regular admission kind.

**Qualification** (UI: qualificação):
Both an event (the qualification exam, assessed by an ExaminingBoard) and the milestone of passing it. A Student who passes is qualified; the milestone is a registered fact that coexists with a `regular` or `in_extension` situation. Also appears as a Stage in the WorkPlan.
_Avoid_: qualifying, prelim.

**Defense** (UI: defesa):
The public session where a Student defends the Dissertation before an ExaminingBoard, which assigns Aprovado or Não Aprovado (IN IV). Both an event and the final milestone toward conclusion. Also appears as a Stage in the WorkPlan.
_Avoid_: thesis defense, viva.

**ExaminationSchedule** (UI: agendamento):
The scheduled date, time, location, and title for a Qualification or Defense event. Scheduling an examination is distinct from registering its result.
_Avoid_: defense record, result.

**ReviewStatus** (UI: situação de revisão):
The state of an Advisor-submitted record that Coordination must confirm: draft (rascunho), confirmed (confirmado), or rejected (devolvido para correção). Used for ExaminationSchedule and ExaminingBoard.
_Avoid_: approval status, task status.

**ExaminingBoard** (UI: banca examinadora):
The panel that assesses a Qualification or a Defense. For a Defense, at least three doctors with at least one external to the program, presided over by the advisor (IN IV).
_Avoid_: committee, jury, panel.

**Dissertation** (UI: dissertação):
The Student's final research work, defended at the Defense and, once approved and corrected, delivered as its FinalVersion.
_Avoid_: thesis, monograph.

**FinalVersion** (UI: versão final):
The corrected dissertation delivered after an approved Defense; an integralization requirement.
_Avoid_: final copy, camera-ready.

**DefenseEligibility** (UI: aptidão à defesa):
An inferred predicate: a Student is defense-eligible when all IN IV conditions hold (24 credits with at least 12 from courses, presented at at least one ProgressSeminar, TeachingInternship done and approved unless waived, proficiency approved, qualification approved, and a published or accepted Qualis A4-or-higher paper or a patent). Derived by the engine, coexists with a `regular` or `in_extension` situation.
_Avoid_: `in_defense`, defense status, readiness.

**QualificationEligibility** (UI: aptidão à qualificação):
An inferred predicate: a Student is qualification-eligible when the institutional minimum conditions hold and every applicable Requirement for qualification is fulfilled. QualificationEligibility does not by itself register an approved Qualification.
_Avoid_: qualification status, qualified.

**ConclusionEligibility** (UI: aptidão à conclusão):
An inferred predicate: a Student is conclusion-eligible when every applicable ChecklistItem is fulfilled. ConclusionEligibility does not change AcademicSituation by itself; Coordination confirms conclusion before the Student becomes concluded.
_Avoid_: concluded status, graduation status.

**ProgressSeminar** (UI: seminário de andamento):
A mandatory session where a Student presents research progress to advisors and peers. Presenting at least once is a defense precondition; it is also a credit-bearing component.
_Avoid_: seminar, progress report.

**TeachingInternship** (UI: estágio de docência):
A mandatory credit-bearing component (a supervised teaching activity) and a defense precondition, unless waived by credit recognition.
_Avoid_: docence internship, teaching assistantship.

**Proficiency** (UI: proficiência):
The foreign-language proficiency exam, a defense precondition and an integralization requirement.
_Avoid_: language test.

**IntegralizationChecklist** (UI: checklist de integralização):
The set of requirements a Student must meet to conclude the program (minimum credits, credits per group, proficiency, qualification, teaching internship, progress seminar, validated creditable activity, defense, final version), each tracked as a ChecklistItem.
_Avoid_: requirements list, graduation checklist.

**NormativeInstruction** (UI: instrução normativa):
A formal program norm that groups academic requirements and policy text, with a code, title, validity period, and active state. A NormativeInstruction can change over time, and new instructions can be added by Coordination.
_Avoid_: rule document, regulation (too broad), policy file.

**Requirement** (UI: exigência):
A condition a Student must satisfy under a NormativeInstruction to progress or conclude the program. Requirements may apply by regime, admission semester, and one or more academic events such as qualification, defense, or conclusion; applicable Requirements can appear as fulfilled or pending in a checklist.
_Avoid_: rule (too implementation-oriented), checklist item (the ChecklistItem is the displayed tracking entry).

**RequirementType** (UI: tipo de exigência):
A predefined kind of Requirement that Coordination can configure with parameters, such as minimum credits, approved milestone, or qualifying production. RequirementType limits free-form rule editing while keeping NormativeInstructions configurable.
_Avoid_: rule template, condition class.

**RequirementApplicability** (UI: aplicabilidade da exigência):
The scope that determines which Students a Requirement applies to, such as StudentRegime, admission semester, and whether it retroactively applies to current Students.
_Avoid_: audience, target, filter.

**RequirementFulfillment** (UI: cumprimento da exigência):
The satisfaction state of a Requirement for a Student, derived from official academic facts such as approved qualification, approved defense, credits, proficiency, or final version delivery. RequirementFulfillment is distinct from StageCompletion.
_Avoid_: stage completion, task completion.

**ChecklistItem** (UI: item do checklist):
A displayed tracking entry for one Requirement that applies to a Student, with a status and normative origin. The set of items is derived from applicable Requirements.
_Avoid_: requirement, entry.

**ChecklistItemStatus** (UI: situação do item):
The state of a ChecklistItem: `fulfilled` (cumprido), `pending` (pendente), or `not_applicable` (não aplicável). Student-facing views may hide `not_applicable` items by default.
_Avoid_: `at_risk` (removed), done, todo.

**DeadlineExtension** (UI: prorrogação de prazo):
A request to postpone a Student's maximum integralization deadline, carrying a justification, the advisor's opinion, and an updated study plan. When granted, it moves the Student to `in_extension` and updates the live WorkPlan. Rules on how many are allowed are _configurable_.
_Avoid_: postponement, prorogation.

**EnrollmentLock** (UI: trancamento de matrícula):
A Student's request to suspend enrollment, with a justification, judged by the program council. Distinct from a DeadlineExtension.
_Avoid_: suspension, freeze.

**Leave** (UI: licença):
An authorized absence whose duration is not counted toward the integralization deadline. Distinct from an EnrollmentLock.
_Avoid_: leave of absence, vacation.

## Flagged ambiguities

**"regular"** carries two senses. In StudentRegime it is the admission kind (regular vs special). In AcademicSituation it is the in-course lifecycle state (vs `in_extension`/`concluded`/`dismissed`). They live in distinct fields, so both keep the label "regular"; disambiguate by concept (regime vs situation) when it matters.

## Example dialogue

**Dev:** A student finished her qualification. Does that change her academic situation to "qualified"?

**Coordinator:** No. AcademicSituation only holds `regular`, `in_extension`, `concluded`, or `dismissed`. Qualification is a milestone that coexists with the situation, so she is still `regular` and now also qualified.

**Dev:** She published two papers in the same event. Same credit, then?

**Coordinator:** Not necessarily. The Venue gives them the same venue-anchored relevance, say the same Qualis band. But each Production carries its own production-anchored assessments and its own observation. If one paper's dataset is widely used, that nuance lives in its observation and can justify different handling.

**Dev:** What makes her defense-eligible?

**Coordinator:** That is inferred, not registered. The engine checks the IN IV conditions: 24 credits with at least 12 from courses, presented at a progress seminar, teaching internship done, proficiency and qualification approved, and a Qualis A4-or-higher paper or a patent. When all hold, she is defense-eligible while still `regular`.

**Dev:** And a special-regime student?

**Coordinator:** She is in special regime, so she has no study plan and no extension track. Her situation can only be `regular`, `concluded`, or `dismissed`. She just takes isolated courses.
