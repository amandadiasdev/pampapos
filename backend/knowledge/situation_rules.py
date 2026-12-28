"""Declarative clauses and facts assembly for academic situation policies (ADR 0002, 0005).

SITUATION_RULES defines the situation_allowed logic rule. Clauses are data;
the resolution mechanism lives in the engine.
"""

SITUATION_RULES: list[tuple] = [
    (
        "situation_allowed",
        ("allowed", "?situation"),
        [
            ("regime_allows", "?situation"),
        ],
    ),
]


def assemble_situation_facts(regime: str, program_config: dict) -> list[tuple]:
    """Builds the ephemeral fact base for a student's regime and program configuration.

    Args:
        regime (str): The admission regime ("regular" or "special").
        program_config (dict): Configuration dictionary carrying the allowed situations.

    Returns:
        facts (list[tuple]): Fact tuples ready for the engine query.
    """
    facts = []

    # Emitting allowed situation facts based on program configuration
    for situation in program_config.get("allowed_situations", []):
        facts.append(("regime_allows", situation))

    return facts