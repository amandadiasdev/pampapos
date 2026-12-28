# Academic situation split from milestones; enrollment carries regime

The assignment brief models AcademicSituation as one flat enum mixing lifecycle states
with milestones (regular, in extension, at-risk, qualified, in-defense, concluded,
dismissed). That conflates independent facts, so we redesign it and ground the model in
the regiment and instruções normativas instead.

## Decisions

- **AcademicSituation is a mutually exclusive lifecycle state**, exactly one of `regular`,
  `in_extension`, `concluded`, `dismissed`. It is a registered fact.

- **`at_risk` and `in_defense` are removed.** `at_risk` was too loose: a qualified or
  defense-eligible Student could equally be "at risk" depending on elapsed time, so it
  carried no clear predicate and is dropped everywhere, including ChecklistItem status
  (now only fulfilled/pending). `in_defense` is replaced by the inferred predicate
  DefenseEligibility. A reader expecting the brief's states will not find these two; this
  is deliberate.

- **Milestones coexist with the lifecycle state.** `qualified` (registered) and
  defense-eligible (inferred from the real IN IV conditions) are not situation states; a
  `regular` or `in_extension` Student may hold either or both. This is why a flat enum did
  not fit.

- **Every Student is identified by an Enrollment carrying a StudentRegime** (regular or
  special), modeling special-regime students from IN VI even though the brief omits them.
  The available AcademicSituation states depend on regime: special-regime students reach
  only `regular`, `concluded`, or `dismissed`, since they have no full program bond and no
  extension track.

- **Deadline concepts are distinct.** DeadlineExtension (postpones the deadline, moves to
  `in_extension`), EnrollmentLock (suspends enrollment), and Leave (absence not counted
  toward the deadline) are separate terms, not one notion.
