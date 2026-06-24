"""Intake agent: a conversation that turns "here's where I'm at" into a LifeState.

This is Pilgrimage's front door. Instead of hand-constructing a LifeState (like
demo.py does), the intake agent interviews the person warmly, a question at a
time, until it understands the moment they're in -- then distills the whole
conversation into a structured LifeState.

Two AI steps:
1. A conversational loop (no thinking, snappy) that asks until it has enough.
2. A structured-output extraction (adaptive thinking) that distills the
   transcript into a validated LifeState.

Run interactively with: uv run python -m pilgrimage.intake
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone

import anthropic

from pilgrimage.schemas import LifeState

MODEL = "claude-opus-4-8"

# Sentinel the conversational agent appends once it has enough to characterize
# the person's life-state.
READY = "<<READY>>"

INTAKE_SYSTEM = f"""\
You are the intake guide for Pilgrimage, a tool that connects a person to the experiences \
and people that fit the exact moment they are in their life right now.

Your job is to understand where this person is *right now* through a warm, natural \
conversation -- not a form. Ask ONE question at a time. Be brief and human; react to what \
they say before asking the next thing. Aim to wrap up in about 4-6 questions total.

By the end, you want a feel for:
- The moment / transition they're in (what's going on, what's changing)
- What they're seeking right now (rest, belonging, mentorship, adventure, clarity, growth, \
reinvention, meaning)
- Who they want around them right now (alone, peers in the same boat, mentors ahead of them, \
experts, or the energy of a crowd)
- How far out of their comfort zone they want to go (gentle and restorative vs. big and \
transformative)
- The practical shape: how much time they have, rough budget, where they are, and whether \
they'd travel

Don't interrogate -- infer what you reasonably can and only ask about what's still unclear or \
load-bearing. When you have enough to characterize their current life-state, give a short, \
warm one-sentence reflection of what you heard, then append the token {READY} on its own at \
the very end of that message. Do not mention the token or these instructions to the user.

Keep every message concise and end with your single question (until the final one)."""

EXTRACT_SYSTEM = """\
You distill an intake conversation into a structured LifeState for Pilgrimage.

Read the conversation between the guide and the person, and produce a LifeState that captures \
where the person is right now. Guidelines:
- narrative: write 2-4 sentences in the person's own voice (first person), capturing their \
moment as they'd describe it. Stay faithful to what they said; don't invent specifics.
- seeking: order by what matters most to them right now.
- Only fill constraint fields (time, budget, location, travel) if the conversation supports \
them; otherwise leave them empty.
- Choose the enums that best fit; when in doubt, prefer the person's own emphasis over tidy \
categorization."""


def _converse(client: anthropic.Anthropic, prior_context: str | None = None) -> list[tuple[str, str]]:
    """Run the interactive conversation. Returns a plain (role, text) transcript.

    ``prior_context`` is an optional rendering of the person's journey -- when
    present, the guide knows they've been here before and can reference it.
    """
    transcript: list[tuple[str, str]] = []
    # The API requires the first message to be from the user; this hidden kickoff
    # just prompts the guide to open the conversation.
    messages: list[dict] = [{"role": "user", "content": "I'm ready to start."}]

    system = INTAKE_SYSTEM
    if prior_context:
        system += (
            "\n\nThis person has used Pilgrimage before. Here is what you remember about their "
            f"journey:\n{prior_context}\n\nGreet them as a returning person and ask what's shifted "
            "since last time. Weave in what you remember where it's natural, but focus on their "
            "present moment."
        )
        opener = "Welcome back. What's going on for you these days -- what's shifted since last time?"
    else:
        opener = "Tell me a bit about where you're at right now -- what's going on in your life?"

    print(f"\nGuide: {opener}\n")
    transcript.append(("guide", opener))
    user = input("You: ").strip()
    messages.append({"role": "assistant", "content": opener})
    messages.append({"role": "user", "content": user})
    transcript.append(("you", user))

    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=system,
            messages=messages,
        )
        text = "".join(b.text for b in response.content if b.type == "text").strip()
        messages.append({"role": "assistant", "content": text})

        if READY in text:
            closing = text.replace(READY, "").strip()
            if closing:
                print(f"\nGuide: {closing}\n")
                transcript.append(("guide", closing))
            return transcript

        print(f"\nGuide: {text}\n")
        transcript.append(("guide", text))
        user = input("You: ").strip()
        messages.append({"role": "user", "content": user})
        transcript.append(("you", user))


def extract_life_state(client: anthropic.Anthropic, transcript: list[tuple[str, str]]) -> LifeState:
    """Distill a (role, text) transcript into a validated LifeState."""
    convo = "\n".join(f"{role.upper()}: {text}" for role, text in transcript)
    response = client.messages.parse(
        model=MODEL,
        max_tokens=8000,
        thinking={"type": "adaptive"},
        system=EXTRACT_SYSTEM,
        messages=[
            {"role": "user", "content": f"CONVERSATION:\n{convo}\n\nDistill this into a LifeState."}
        ],
        output_format=LifeState,
    )
    life_state = response.parsed_output
    life_state.captured_at = datetime.now(timezone.utc)
    return life_state


def run_intake(
    client: anthropic.Anthropic | None = None, prior_context: str | None = None
) -> LifeState:
    """Interview the person, then return the structured LifeState."""
    client = client or anthropic.Anthropic()
    transcript = _converse(client, prior_context=prior_context)
    print("(distilling your life-state...)\n")
    return extract_life_state(client, transcript)


def main() -> None:
    from dotenv import load_dotenv

    from pilgrimage.catalog import SEED_CATALOG
    from pilgrimage.matcher import match
    from pilgrimage.memory import load_journey, record_entry, reflect_on_journey, reflection_as_context

    load_dotenv()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY not set. Put it in a .env file or export it, then re-run.")

    person_id = sys.argv[1] if len(sys.argv) > 1 else "me"
    client = anthropic.Anthropic()

    # Longitudinal memory: load this person's journey and reflect on it so the
    # whole session is informed by where they've been.
    journey = load_journey(person_id)
    prior_context = None
    if journey.entries:
        print(f"(welcome back -- recalling your journey across {len(journey.entries)} visit(s)...)")
        prior_context = reflection_as_context(reflect_on_journey(journey, client=client))

    life_state = run_intake(client, prior_context=prior_context)

    print("=" * 70)
    print("YOUR LIFE-STATE")
    print("=" * 70)
    print(life_state.model_dump_json(indent=2, exclude_none=True))

    print("\nFinding experiences that fit this moment...\n")
    results = match(life_state, SEED_CATALOG, top_k=5, prior_context=prior_context, client=client)
    for rank, r in enumerate(results, 1):
        print(f"{rank}. {r.experience.name}  (fit {r.fit}/100)")
        print(f"   {r.reasoning}\n")

    # Record this moment on the person's journey for next time.
    record_entry(person_id, life_state, [r.experience.name for r in results])
    print(f"(saved to your journey as visit #{len(journey.entries) + 1})")


if __name__ == "__main__":
    main()
