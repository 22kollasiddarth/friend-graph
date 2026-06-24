"""Longitudinal memory: a person's life-state is a trajectory, not a snapshot.

A LifeState captures a single moment. But people move through moments -- burnt
out, then recovering, then restless for what's next. This module persists each
life-state into a *journey* and compresses that history into a *reflection*:
a short, useful summary of how the person has been evolving and how that should
shape what we surface for them now.

That compression-of-history-into-context is the core agent-memory pattern. The
reflection is what lets Pilgrimage adapt across sessions instead of treating
every visit as a stranger's first.

Journeys persist as JSON under data/journeys/<person_id>.json (gitignored --
it's personal data).
"""

from __future__ import annotations

import re
from pathlib import Path

import anthropic
from pydantic import BaseModel, Field

from pilgrimage.schemas import LifeState

MODEL = "claude-opus-4-8"

JOURNEY_DIR = Path(__file__).resolve().parent.parent / "data" / "journeys"


# ── Persistence ─────────────────────────────────────────────────────


class JourneyEntry(BaseModel):
    """One point on a person's journey: the life-state, and what we surfaced for it."""

    life_state: LifeState
    recommended: list[str] = Field(default_factory=list, description="Names of experiences surfaced at the time")


class Journey(BaseModel):
    """A person's ordered history of life-states."""

    person_id: str
    entries: list[JourneyEntry] = Field(default_factory=list)


def _journey_path(person_id: str) -> Path:
    # Keep person_id filesystem-safe.
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", person_id)
    return JOURNEY_DIR / f"{safe}.json"


def load_journey(person_id: str) -> Journey:
    """Load a person's journey, or an empty one if they're new."""
    path = _journey_path(person_id)
    if path.exists():
        return Journey.model_validate_json(path.read_text())
    return Journey(person_id=person_id)


def save_journey(journey: Journey) -> None:
    JOURNEY_DIR.mkdir(parents=True, exist_ok=True)
    _journey_path(journey.person_id).write_text(journey.model_dump_json(indent=2))


def record_entry(person_id: str, life_state: LifeState, recommended: list[str]) -> Journey:
    """Append a new point to the person's journey and persist it."""
    journey = load_journey(person_id)
    journey.entries.append(JourneyEntry(life_state=life_state, recommended=recommended))
    save_journey(journey)
    return journey


# ── Reflection (the memory step) ────────────────────────────────────


class JourneyReflection(BaseModel):
    """Compressed memory of a person's journey, used to adapt future sessions."""

    arc: str = Field(..., description="A short narrative of how this person's life-state has evolved over time")
    recurring_threads: list[str] = Field(
        default_factory=list, description="Themes, needs, or tensions that keep showing up across visits"
    )
    now_vs_before: str = Field(..., description="What has most changed about where they are now versus before")
    matching_guidance: str = Field(
        ...,
        description=(
            "1-2 sentences on how this history should shape what we surface now -- e.g. build on a "
            "thread, avoid re-surfacing something that didn't land, or honor how they've grown."
        ),
    )


REFLECT_SYSTEM = """\
You hold the long-term memory for Pilgrimage, a tool that connects a person to experiences and \
people that fit the moment they're in. You are given a person's JOURNEY -- an ordered history of \
the life-states they've been in over time, plus what was surfaced for them at each point.

Produce a reflection that captures how this person has been moving through their life: the arc of \
how their state has evolved, the threads that recur, what's most changed about where they are now, \
and concrete guidance for how this history should shape what we surface for them next. Be specific \
and grounded in their actual journey -- this is memory, not generic advice. If there is only one \
entry, treat it as the start of a journey: describe the moment and note there's no prior arc yet."""


def _format_entry(i: int, entry: JourneyEntry) -> str:
    ls = entry.life_state
    when = ls.captured_at.date().isoformat() if ls.captured_at else "unknown date"
    lines = [
        f"Entry {i + 1} ({when}) -- {ls.transition}",
        f"  Narrative: {ls.narrative}",
        f"  Seeking: {', '.join(n.value for n in ls.seeking)}",
        f"  Wanted around them: {', '.join(p.value for p in ls.people_orientation) or 'unspecified'}",
        f"  Intensity appetite: {ls.intensity_appetite.value}",
    ]
    if ls.feelings:
        lines.append(f"  Feelings: {', '.join(ls.feelings)}")
    if entry.recommended:
        lines.append(f"  We surfaced: {', '.join(entry.recommended)}")
    return "\n".join(lines)


def reflect_on_journey(
    journey: Journey, client: anthropic.Anthropic | None = None
) -> JourneyReflection | None:
    """Compress a journey into a reflection. Returns None for an empty journey."""
    if not journey.entries:
        return None
    client = client or anthropic.Anthropic()

    journey_block = "\n\n".join(_format_entry(i, e) for i, e in enumerate(journey.entries))
    response = client.messages.parse(
        model=MODEL,
        max_tokens=8000,
        thinking={"type": "adaptive"},
        system=REFLECT_SYSTEM,
        messages=[{"role": "user", "content": f"JOURNEY:\n{journey_block}\n\nReflect on this journey."}],
        output_format=JourneyReflection,
    )
    return response.parsed_output


def reflection_as_context(reflection: JourneyReflection | None) -> str | None:
    """Render a reflection into a compact context string for intake/matching, or None."""
    if reflection is None:
        return None
    parts = [f"Arc so far: {reflection.arc}", f"What's changed recently: {reflection.now_vs_before}"]
    if reflection.recurring_threads:
        parts.append("Recurring threads: " + "; ".join(reflection.recurring_threads))
    parts.append(f"Guidance: {reflection.matching_guidance}")
    return "\n".join(parts)
