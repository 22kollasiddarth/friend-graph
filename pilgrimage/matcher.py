"""LLM-only matcher: given a LifeState, rank the experiences that fit it.

This is the heart of Pilgrimage. v1 is deliberately LLM-only -- no embeddings,
no vector store. We hand Claude the person's current life-state and the whole
catalog, and ask it to rank the experiences that fit *this person at this
moment* and explain why. Later versions can add an embedding pre-filter for
larger catalogs, but the reasoning quality of a single strong model over a
small catalog is the right place to start.

Requires ANTHROPIC_API_KEY in the environment (or a .env file).
"""

from __future__ import annotations

import anthropic
from pydantic import BaseModel, Field

from pilgrimage.schemas import Experience, LifeState

MODEL = "claude-opus-4-8"


# ── Structured output the matcher returns ───────────────────────────


class Match(BaseModel):
    """One ranked experience, with the model's reasoning."""

    experience_index: int = Field(..., description="0-based index into the provided catalog list")
    fit: int = Field(..., description="How well this experience fits the person's current life-state, 0-100")
    reasoning: str = Field(
        ...,
        description=(
            "2-3 sentences on why this fits THIS person at THIS moment. Reference their specific "
            "situation and which axes align (the need it serves, the people dimension, the intensity, "
            "and whether it fits their constraints)."
        ),
    )


class MatchResult(BaseModel):
    matches: list[Match] = Field(..., description="Experiences ranked best-fit first")


class RankedExperience(BaseModel):
    """A matched experience paired with the model's verdict. The matcher's return type."""

    experience: Experience
    fit: int
    reasoning: str


# ── Prompt construction ─────────────────────────────────────────────

SYSTEM = """\
You are the matching engine for Pilgrimage, a tool that connects a person to the \
experiences and people that fit the exact moment they are in their life right now.

You are given a person's current LIFE-STATE and a CATALOG of experiences. Your job is \
to rank the experiences that best fit this person at this moment, and explain why.

How to judge fit -- weigh these together, do not just keyword-match:
- NEED: does what the experience offers meet what the person is seeking right now?
- PEOPLE: does the experience's people dimension (how central human connection is, and \
what kind -- peers in the same state, guides ahead, experts, crowd, or solitude) match \
what this person wants around them right now?
- INTENSITY: does the experience's intensity match how far out of their comfort zone they \
want to go?
- CONSTRAINTS: is it realistic given their time, budget, and location?
- The narratives carry nuance the structured fields miss -- read them.

If JOURNEY CONTEXT is provided, this person has used Pilgrimage before -- use it. Build on \
threads that matter to them, account for how they've grown, and avoid re-surfacing something \
that clearly didn't land. Don't let the past override the present moment, but let it inform \
the choice between otherwise-close matches.

Return the best matches ranked first. It is better to return a few strong matches than to \
pad the list with weak ones. Each reasoning should speak to the person directly and \
concretely about their moment, not in generalities."""


def _format_life_state(ls: LifeState) -> str:
    lines = [
        f"Narrative (their own words): {ls.narrative}",
        f"Transition: {ls.transition}",
    ]
    if ls.domain:
        lines.append(f"Domain: {ls.domain}")
    lines.append(f"Seeking (priority order): {', '.join(n.value for n in ls.seeking)}")
    if ls.people_orientation:
        lines.append(f"Wants around them: {', '.join(p.value for p in ls.people_orientation)}")
    lines.append(f"Intensity appetite: {ls.intensity_appetite.value}")
    if ls.feelings:
        lines.append(f"Feelings: {', '.join(ls.feelings)}")
    constraints = []
    if ls.time_available:
        constraints.append(f"time={ls.time_available}")
    if ls.budget:
        constraints.append(f"budget={ls.budget}")
    if ls.location:
        constraints.append(f"location={ls.location}")
    if ls.willing_to_travel is not None:
        constraints.append(f"willing_to_travel={ls.willing_to_travel}")
    if constraints:
        lines.append("Constraints: " + ", ".join(constraints))
    return "\n".join(lines)


def _format_experience(i: int, e: Experience) -> str:
    lines = [
        f"[{i}] {e.name}",
        f"    {e.narrative}",
        f"    offers: {', '.join(n.value for n in e.offers)}",
        f"    people_mode: {', '.join(p.value for p in e.people_mode) or 'none'}  "
        f"people_centrality: {e.people_centrality:.2f}  intensity: {e.intensity.value}",
    ]
    logistics = []
    if e.duration:
        logistics.append(f"duration={e.duration}")
    if e.cost:
        logistics.append(f"cost={e.cost}")
    if e.location:
        logistics.append(f"location={e.location}")
    if logistics:
        lines.append("    " + "  ".join(logistics))
    return "\n".join(lines)


def match(
    life_state: LifeState,
    catalog: list[Experience],
    top_k: int = 5,
    prior_context: str | None = None,
    client: anthropic.Anthropic | None = None,
) -> list[RankedExperience]:
    """Rank the catalog against a life-state and return the top_k with reasoning.

    ``prior_context`` is an optional rendering of the person's journey (see
    memory.reflection_as_context) -- when present, the matcher uses it to adapt
    across sessions rather than treating the person as brand new.
    """
    client = client or anthropic.Anthropic()

    catalog_block = "\n\n".join(_format_experience(i, e) for i, e in enumerate(catalog))
    journey_block = f"JOURNEY CONTEXT (this person's history with Pilgrimage):\n{prior_context}\n\n" if prior_context else ""
    user = (
        f"{journey_block}"
        "PERSON'S CURRENT LIFE-STATE:\n"
        f"{_format_life_state(life_state)}\n\n"
        "CATALOG OF EXPERIENCES:\n"
        f"{catalog_block}\n\n"
        f"Return up to {top_k} experiences that best fit this person right now, ranked best-fit first, "
        "by their catalog index."
    )

    response = client.messages.parse(
        model=MODEL,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        system=SYSTEM,
        messages=[{"role": "user", "content": user}],
        output_format=MatchResult,
    )

    result = response.parsed_output
    ranked: list[RankedExperience] = []
    for m in result.matches:
        if 0 <= m.experience_index < len(catalog):
            ranked.append(
                RankedExperience(
                    experience=catalog[m.experience_index],
                    fit=m.fit,
                    reasoning=m.reasoning,
                )
            )
    ranked.sort(key=lambda r: r.fit, reverse=True)
    return ranked[:top_k]
