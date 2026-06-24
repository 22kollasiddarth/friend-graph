"""Core data models for Pilgrimage.

The two central entities are :class:`LifeState` (where a person is right now)
and :class:`Experience` (something we can route them to). The matcher is just
the conversation between the two.

Design principle: both schemas share a vocabulary on the axes that matter for
matching -- a life-state says what it's *seeking*, an experience says what it
*offers*, using the same enum. That symmetry keeps matching explainable instead
of being a black box. Each entity also keeps a rich free-text ``narrative`` as
its soul (that's what gets embedded and reasoned over); the structured fields
are the distilled axes used for filtering and explanation.
"""

from __future__ import annotations

from enum import Enum
from datetime import datetime

from pydantic import BaseModel, Field


# ── Shared vocabulary ───────────────────────────────────────────────
# Both schemas speak these so the matcher can line "seeking" up with
# "offers", and "people orientation" up with "people mode".


class Need(str, Enum):
    """What a person seeks / what an experience offers."""

    DECOMPRESS = "decompress"      # rest, recover, disappear for a bit
    BELONGING = "belonging"        # community, find your people
    MENTORSHIP = "mentorship"      # guidance from someone ahead of you
    ADVENTURE = "adventure"        # novelty, getting out of the rut
    CLARITY = "clarity"            # direction, figuring out what's next
    GROWTH = "growth"              # build a skill, level up in a field
    REINVENTION = "reinvention"    # fresh start, become someone new
    MEANING = "meaning"            # reflection, perspective, purpose


class PeopleMode(str, Enum):
    """How human-connection-centered an experience is / what a person wants."""

    SOLITUDE = "solitude"  # alone, by design
    PEERS = "peers"        # others in the same life-state, going through it together
    GUIDES = "guides"      # mentors a step ahead who've lived this transition
    EXPERTS = "experts"    # learn from people who know the domain
    CROWD = "crowd"        # energy of many strangers, ambient connection


class Intensity(str, Enum):
    """The cozy <-> epic axis."""

    GENTLE = "gentle"      # restorative, low effort
    MODERATE = "moderate"
    STRETCH = "stretch"    # pushes you a bit
    TRANSFORMATIVE = "transformative"  # big, out-of-comfort-zone


# ── Life-state: where you are *right now* ───────────────────────────


class LifeState(BaseModel):
    """A snapshot of where a person is in their life right now.

    Life-states are temporal -- this is a point-in-time reading, expected to
    evolve. The matcher works on the structured axes; the ``narrative`` carries
    the nuance the enums can't.
    """

    # The soul -- raw self-description, captured by the intake agent. Embedded.
    narrative: str = Field(..., description="In the person's own words: what's going on right now")

    # The defining moment / transition
    transition: str = Field(
        ..., description="The phase or event they're in, e.g. 'just graduated', 'pivoting into AI', 'burnt out'"
    )
    domain: str | None = Field(None, description="Area of life this is about, e.g. 'career', 'identity', 'robotics/AI'")

    # The matchable axes
    seeking: list[Need] = Field(..., description="What they need right now (ordered by priority)")
    people_orientation: list[PeopleMode] = Field(
        default_factory=list, description="Who they want around them right now"
    )
    intensity_appetite: Intensity = Field(..., description="How far out of their comfort zone they want to go")

    # Emotional read (free-form tags -- feelings resist enums)
    feelings: list[str] = Field(
        default_factory=list, description="e.g. 'unmoored', 'restless', 'drained', 'hopeful'"
    )

    # Constraints -- what's actually possible
    time_available: str | None = Field(None, description="e.g. 'a free weekend', 'a month between jobs', 'a few evenings'")
    budget: str | None = Field(None, description="e.g. 'broke', 'a few hundred', 'flexible'")
    location: str | None = Field(None, description="Where they are now")
    willing_to_travel: bool | None = None

    # Meta -- life-states are temporal; this is a snapshot
    captured_at: datetime | None = None


# ── Experience: something we can route you to ───────────────────────


class Experience(BaseModel):
    """Something a person can be routed to.

    The single unit of output. People aren't a separate category -- they're a
    dimension *within* experiences, captured by ``people_centrality`` (how much
    the experience is about human connection) and ``people_mode`` (what kind).
    """

    name: str
    # The soul -- rich description. Embedded and used for "why this fits you".
    narrative: str = Field(..., description="What this experience actually is and what it feels like")

    # The matchable axes (mirror LifeState)
    offers: list[Need] = Field(..., description="Which needs this serves")
    people_mode: list[PeopleMode] = Field(default_factory=list, description="How/what kind of people are involved")
    people_centrality: float = Field(
        0.5, ge=0, le=1, description="0 = purely activity, 1 = purely about the people"
    )
    intensity: Intensity

    domain: str | None = Field(None, description="Field/topic if relevant, e.g. 'AI/robotics', 'outdoors'")
    character: list[str] = Field(
        default_factory=list, description="What it does for you: 'restorative', 'expansive', 'grounding'"
    )

    # Logistics -- matched against LifeState constraints
    duration: str | None = Field(None, description="e.g. 'a weekend', '3 hours', '2 weeks'")
    cost: str | None = Field(None, description="e.g. 'free', '$200', '$2k+'")
    location: str | None = Field(None, description="Where it happens, or 'anywhere/remote'")
    group_size: str | None = Field(None, description="e.g. '1:1', 'small group', '100+'")

    # One-time event vs. ongoing/anytime
    is_recurring: bool = True
    happens_on: datetime | None = Field(None, description="For one-time events")

    source: str | None = Field(None, description="Where this came from")
