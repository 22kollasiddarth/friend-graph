"""A hand-written seed catalog of experiences.

This is deliberately small and curated -- enough to match against and, more
importantly, to stress-test whether the :class:`Experience` schema can actually
capture the range of real things a person might be routed to. The entries span
the full ``people_centrality`` spectrum (solo cabin at 0.0 -> 1:1 mentor at 1.0),
every :class:`Need`, and every :class:`Intensity` level.

Run ``uv run python -m pilgrimage.catalog`` to print a summary table.
"""

from __future__ import annotations

from pilgrimage.schemas import Experience, Intensity, Need, PeopleMode

SEED_CATALOG: list[Experience] = [
    # ── Pure solitude (people_centrality ~0.0) ──────────────────────
    Experience(
        name="Offline cabin weekend",
        narrative=(
            "Two nights alone in a cabin with no wifi. Walks, a stack of books, "
            "cooking slowly. Nothing to do and no one to answer to."
        ),
        offers=[Need.DECOMPRESS],
        people_mode=[PeopleMode.SOLITUDE],
        people_centrality=0.0,
        intensity=Intensity.GENTLE,
        character=["restorative", "grounding"],
        duration="a weekend",
        cost="$200",
        location="anywhere rural within a short drive",
        group_size="1",
    ),
    Experience(
        name="Silent meditation retreat",
        narrative=(
            "Several days of total silence and structured meditation. No phone, no "
            "talking, no eye contact. Confronting -- you end up alone with your own mind."
        ),
        offers=[Need.MEANING, Need.CLARITY, Need.DECOMPRESS],
        people_mode=[PeopleMode.SOLITUDE],
        people_centrality=0.05,
        intensity=Intensity.TRANSFORMATIVE,
        character=["confronting", "clarifying", "still"],
        duration="3-10 days",
        cost="donation / $0-500",
        location="retreat centers, varies",
        group_size="silent group, but experienced alone",
    ),
    Experience(
        name="One-way ticket solo trip",
        narrative=(
            "Book a flight somewhere you've never been with no fixed plan. Navigate a "
            "foreign place by yourself, change your mind daily, talk to whoever you meet."
        ),
        offers=[Need.ADVENTURE, Need.REINVENTION, Need.CLARITY],
        people_mode=[PeopleMode.SOLITUDE],
        people_centrality=0.15,
        intensity=Intensity.TRANSFORMATIVE,
        character=["expansive", "destabilizing", "freeing"],
        duration="1-4 weeks",
        cost="$1k+",
        location="abroad",
        group_size="1",
    ),
    # ── Activity-centered, light on people (~0.2-0.4) ───────────────
    Experience(
        name="Career-pivot sabbatical month",
        narrative=(
            "A deliberate month off between chapters. Structure your own days around "
            "exploring a new direction -- read, build small things, take meetings, think."
        ),
        offers=[Need.REINVENTION, Need.CLARITY],
        people_mode=[PeopleMode.SOLITUDE],
        people_centrality=0.2,
        intensity=Intensity.TRANSFORMATIVE,
        character=["spacious", "directional"],
        duration="~1 month",
        cost="cost of living",
        location="anywhere",
        group_size="1",
    ),
    Experience(
        name="Creative residency",
        narrative=(
            "A few weeks somewhere dedicated to making one thing -- writing, music, art. "
            "Mostly heads-down, with a small handful of other makers around for dinners."
        ),
        offers=[Need.GROWTH, Need.MEANING, Need.REINVENTION],
        people_mode=[PeopleMode.SOLITUDE, PeopleMode.PEERS],
        people_centrality=0.3,
        intensity=Intensity.STRETCH,
        character=["expansive", "focused"],
        duration="1-4 weeks",
        cost="varies / sometimes funded",
        location="residency centers worldwide",
        group_size="small group",
    ),
    Experience(
        name="Intensive skills bootcamp",
        narrative=(
            "A short, demanding class to go from zero to capable in a hard skill, taught "
            "by people who do it for real. Long days, fast feedback, steep curve."
        ),
        offers=[Need.GROWTH],
        people_mode=[PeopleMode.EXPERTS, PeopleMode.PEERS],
        people_centrality=0.35,
        intensity=Intensity.STRETCH,
        character=["challenging", "energizing"],
        duration="days to weeks",
        cost="$$-$$$",
        location="in-person or remote",
        group_size="small cohort",
    ),
    # ── Balanced activity + people (~0.5-0.7) ───────────────────────
    Experience(
        name="Big field conference / festival",
        narrative=(
            "Thousands of people who care about the same thing you do, all in one place "
            "for a few days. Talks, hallway conversations, late-night side events."
        ),
        offers=[Need.ADVENTURE, Need.BELONGING, Need.GROWTH],
        people_mode=[PeopleMode.CROWD, PeopleMode.EXPERTS],
        people_centrality=0.5,
        intensity=Intensity.STRETCH,
        character=["energizing", "overwhelming", "inspiring"],
        duration="2-5 days",
        cost="$$-$$$",
        location="major cities",
        group_size="100s-1000s",
    ),
    Experience(
        name="Hackathon weekend",
        narrative=(
            "48 hours building something with other people trying to break into the same "
            "field, with a few mentors floating around to unblock you. You leave with a "
            "project and usually a couple of new friends."
        ),
        offers=[Need.GROWTH, Need.BELONGING],
        people_mode=[PeopleMode.PEERS, PeopleMode.GUIDES],
        people_centrality=0.6,
        intensity=Intensity.STRETCH,
        character=["expansive", "energizing"],
        duration="a weekend",
        cost="free",
        location="tech hubs",
        group_size="50-200",
    ),
    Experience(
        name="Group trek with strangers",
        narrative=(
            "A multi-day hike or trip with a small group you didn't know beforehand. "
            "Shared effort and discomfort outdoors bonds people fast."
        ),
        offers=[Need.ADVENTURE, Need.BELONGING],
        people_mode=[PeopleMode.PEERS],
        people_centrality=0.6,
        intensity=Intensity.STRETCH,
        character=["adventurous", "bonding"],
        duration="3-7 days",
        cost="$$-$$$",
        location="mountains / wilderness",
        group_size="6-12",
    ),
    Experience(
        name="Volunteer / service project",
        narrative=(
            "Show up and work alongside others on something that helps people. The shared "
            "purpose and physical work create connection without small talk."
        ),
        offers=[Need.MEANING, Need.BELONGING],
        people_mode=[PeopleMode.PEERS],
        people_centrality=0.6,
        intensity=Intensity.MODERATE,
        character=["grounding", "meaningful"],
        duration="a day to weeks",
        cost="free",
        location="local or abroad",
        group_size="small group",
    ),
    # ── People-centered (~0.7-1.0) ──────────────────────────────────
    Experience(
        name="Builder/founder cohort fellowship",
        narrative=(
            "A months-long program with a batch of people all making the same leap at the "
            "same time, plus mentors who've done it. The cohort becomes your people."
        ),
        offers=[Need.BELONGING, Need.GROWTH, Need.CLARITY],
        people_mode=[PeopleMode.PEERS, PeopleMode.GUIDES],
        people_centrality=0.75,
        intensity=Intensity.TRANSFORMATIVE,
        character=["expansive", "bonding", "challenging"],
        duration="1-3 months",
        cost="free or stipended (competitive)",
        location="hubs or remote",
        group_size="10-50 cohort",
    ),
    Experience(
        name="Local field meetup",
        narrative=(
            "A recurring evening gathering of people in a specific field near you. Low "
            "stakes, easy to attend repeatedly, slowly turns strangers into a scene."
        ),
        offers=[Need.BELONGING, Need.GROWTH],
        people_mode=[PeopleMode.PEERS, PeopleMode.EXPERTS],
        people_centrality=0.7,
        intensity=Intensity.GENTLE,
        character=["easy", "recurring"],
        duration="an evening",
        cost="free",
        location="your city",
        group_size="10-40",
    ),
    Experience(
        name="Supper club with strangers",
        narrative=(
            "A curated dinner with a handful of people you've never met, chosen to be "
            "interesting to each other. One good table, one good night."
        ),
        offers=[Need.BELONGING],
        people_mode=[PeopleMode.PEERS, PeopleMode.CROWD],
        people_centrality=0.85,
        intensity=Intensity.MODERATE,
        character=["warm", "surprising"],
        duration="an evening",
        cost="$",
        location="your city",
        group_size="6-10",
    ),
    Experience(
        name="Peer circle for the same transition",
        narrative=(
            "A small, recurring group of people going through the exact thing you are -- "
            "graduating, moving, switching paths. Honest conversation, no performance."
        ),
        offers=[Need.BELONGING, Need.MEANING, Need.CLARITY],
        people_mode=[PeopleMode.PEERS],
        people_centrality=0.9,
        intensity=Intensity.MODERATE,
        character=["intimate", "supportive"],
        duration="recurring, an hour at a time",
        cost="free",
        location="remote or local",
        group_size="4-8",
    ),
    Experience(
        name="1:1 with a mentor who's been there",
        narrative=(
            "A focused conversation with one person a few steps ahead of you on the exact "
            "path you're on. They've made the mistakes you're about to make."
        ),
        offers=[Need.MENTORSHIP, Need.CLARITY],
        people_mode=[PeopleMode.GUIDES],
        people_centrality=1.0,
        intensity=Intensity.MODERATE,
        character=["clarifying", "reassuring"],
        duration="an hour",
        cost="free or $",
        location="anywhere / remote",
        group_size="1:1",
    ),
]


def _summary() -> None:
    """Print a quick table to eyeball coverage across the key axes."""
    rows = sorted(SEED_CATALOG, key=lambda e: e.people_centrality)
    print(f"{'name':<38}{'ppl':>5}  {'intensity':<15}{'offers'}")
    print("-" * 90)
    for e in rows:
        offers = ", ".join(n.value for n in e.offers)
        print(f"{e.name:<38}{e.people_centrality:>5.2f}  {e.intensity.value:<15}{offers}")
    print("-" * 90)
    print(f"{len(SEED_CATALOG)} experiences")

    all_needs = {n for e in SEED_CATALOG for n in e.offers}
    missing = set(Need) - all_needs
    print("needs covered:", ", ".join(sorted(n.value for n in all_needs)))
    if missing:
        print("NEEDS NOT COVERED:", ", ".join(sorted(n.value for n in missing)))


if __name__ == "__main__":
    _summary()
