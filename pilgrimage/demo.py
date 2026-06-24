"""End-to-end demo: a sample life-state matched against the seed catalog.

Run with: uv run python -m pilgrimage.demo
Requires ANTHROPIC_API_KEY (loaded from a .env file if present).
"""

from __future__ import annotations

import os
import sys

from dotenv import load_dotenv

from pilgrimage.catalog import SEED_CATALOG
from pilgrimage.matcher import match
from pilgrimage.schemas import Intensity, LifeState, Need, PeopleMode

# A sample life-state to test the matcher with. Swap this out to feel how the
# matches change as the moment changes.
SAMPLE = LifeState(
    narrative=(
        "I just graduated and everyone I know is scattering to different cities. I feel unmoored "
        "and a little behind. I'm trying to break into AI and want to find people who are figuring "
        "out the same thing, plus anyone a few steps ahead who can tell me what actually matters."
    ),
    transition="just graduated, breaking into AI",
    domain="career / robotics-AI",
    seeking=[Need.BELONGING, Need.GROWTH, Need.MENTORSHIP],
    people_orientation=[PeopleMode.PEERS, PeopleMode.GUIDES],
    intensity_appetite=Intensity.STRETCH,
    feelings=["unmoored", "restless", "hopeful"],
    time_available="a free weekend",
    budget="a few hundred",
    location="SF Bay Area",
    willing_to_travel=True,
)


def main() -> None:
    load_dotenv()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY not set. Put it in a .env file or export it, then re-run.")

    print("LIFE-STATE:\n" + SAMPLE.narrative + "\n")
    print("Matching against", len(SEED_CATALOG), "experiences...\n")

    results = match(SAMPLE, SEED_CATALOG, top_k=5)

    for rank, r in enumerate(results, 1):
        print(f"{rank}. {r.experience.name}  (fit {r.fit}/100)")
        print(f"   {r.reasoning}\n")


if __name__ == "__main__":
    main()
