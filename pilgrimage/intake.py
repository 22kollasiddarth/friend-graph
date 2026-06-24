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


def _converse(client: anthropic.Anthropic) -> list[tuple[str, str]]:
    """Run the interactive conversation. Returns a plain (role, text) transcript."""
    transcript: list[tuple[str, str]] = []
    # The API requires the first message to be from the user; this hidden kickoff
    # just prompts the guide to open the conversation.
    messages: list[dict] = [{"role": "user", "content": "I'm ready to start."}]

    print("\nGuide: Tell me a bit about where you're at right now -- what's going on in your life?\n")
    transcript.append(("guide", "Tell me about where you're at right now."))
    user = input("You: ").strip()
    messages.append({"role": "assistant", "content": "Tell me a bit about where you're at right now."})
    messages.append({"role": "user", "content": user})
    transcript.append(("you", user))

    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=INTAKE_SYSTEM,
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


def run_intake(client: anthropic.Anthropic | None = None) -> LifeState:
    """Interview the person, then return the structured LifeState."""
    client = client or anthropic.Anthropic()
    transcript = _converse(client)
    print("(distilling your life-state...)\n")
    return extract_life_state(client, transcript)


def main() -> None:
    from dotenv import load_dotenv

    load_dotenv()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY not set. Put it in a .env file or export it, then re-run.")

    client = anthropic.Anthropic()
    life_state = run_intake(client)

    print("=" * 70)
    print("YOUR LIFE-STATE")
    print("=" * 70)
    print(life_state.model_dump_json(indent=2, exclude_none=True))

    # Close the loop: match against the catalog right away.
    from pilgrimage.catalog import SEED_CATALOG
    from pilgrimage.matcher import match

    print("\nFinding experiences that fit this moment...\n")
    for rank, r in enumerate(match(life_state, SEED_CATALOG, top_k=5, client=client), 1):
        print(f"{rank}. {r.experience.name}  (fit {r.fit}/100)")
        print(f"   {r.reasoning}\n")


if __name__ == "__main__":
    main()
