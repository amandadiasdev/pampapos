# Credit model follows the regiment, not the assignment brief

The assignment brief sketches credits with three groups (basic,
specific, technological) and says venue relevance is configurable and not bound to
Qualis. The program's actual rules (Regimento, Instrução Normativa II and III, and the
production-validation sheet) tell a different and more precise story, so we model the
real rules and treat the brief as an illustrative simplification.

## Decisions

- **Course groups come from the regiment, not the brief.** Credits from disciplines are
  classified by curricular group (Group I Computing, Group II Software Engineering, Group
  III, Group IV per IN II). IN II requires 24 total credits, at least 12 credits from
  disciplines, at least 4 credits in Group I, at least 4 credits in Group II, and 4 other
  discipline credits in any of Groups I, II, III, or IV. Estágio de Docência is tracked as
  a separate mandatory milestone with its own credit bounds. The brief's
  basic/specific/technological grouping is dropped. A reader expecting those three labels
  will not find them; this is deliberate.

- **Credit source is its own axis.** A Credit comes from a Course or a Production. Source
  (where the credit came from) is independent of course group (which curricular area a
  discipline belongs to); a discipline has both, a production has only a source and is
  subject to production caps instead.

- **Relevance is a multi-metric model, captured per production.** Rather than a single
  Qualis-bound level on the venue, relevance is modeled as configurable RelevanceMetrics
  (Qualis, H5, SJR, ...), each with its own levels; a Production carries one assessment per
  metric plus a free-text observation. Assessments are captured at submission time because
  IN III scores by the Qualis in force at the time of the request, and metrics evolve (for
  example Qualis recently changed its band set). This keeps relevance parameterizable
  rather than hardcoded to one ever-changing scale.
