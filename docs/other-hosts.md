# How other local LLM RPGs actually work

Notes on public repos people group with this one. Methods only — what the *program* does versus what the *model* is asked to do. Not a recommendation to clone them.

Search results for “LLM RPG” are noisy. Many are chat loops with a Dungeon Master prompt. A few keep state in code. Almost none score the model’s *reply* after it speaks.

---

## Closest in spirit (mechanics in code, model talks)

### open-tabletop-gm
https://github.com/Bobby-Gray/open-tabletop-gm

- Dice, HP, initiative, conditions, calendar: **Python**. The model does not roll.
- Campaign, NPCs, sheets: **Markdown files** on disk.
- They measured local models: around **14B** narration gets usable; a **24B** can lose the plot after a handful of tool calls in a row.
- Still treats the LLM as GM for judgment. Trusts the system prompt more than checking the output.

**Take:** keep tools and math off the model. Do not stack many model calls in one player turn.

### straightjacket
https://github.com/aradix85/straightjacket

- Slogan: the AI **narrates, never decides**.
- You type an action. The **engine** classifies it, rolls, applies results. Then the model writes the scene inside those limits.
- Clocks and resources live in config, not in the prompt.

**Take:** same split as “the host is the stage.” Outcome is not the model’s job.

### llm_RPG (gddickinson)
https://github.com/gddickinson/llm_RPG

- A D&D-style map game. The LLM is **optional**. A heuristic AI runs the world with **zero** API calls.
- NPC talk is **JSON**. The engine **validates** it. Secrets are gated in code.
- “LLM as a pillar, never a crutch.”

**Take:** if the model is off, the game still exists. Check structured output in the program.

### Corvus Story Core
https://github.com/JustLateNightAI/Corvus-Story-Core

- Local HTTP model (llama.cpp / LM Studio / anything OpenAI-shaped).
- Each turn: a narrator pass, then a **hidden GM pass** that extracts stat/item/NPC deltas, then disk is updated.
- Rolling **summaries** so old chat does not fill the window.
- JSON files under a data directory. No cloud.

**Take:** disk is truth; chat is a view. A second hidden LLM pass per turn is extra GPU and extra drift — use only if you must.

### Mørkyn
https://github.com/stelliro/morkyn

- Local-first browser RPG. SQLite owns player, inventory, NPCs, events.
- The model **proposes** world changes; the database is source of truth.
- Token budget / context health as a **panel**, not a hope.

**Take:** show the player when the window is full. Do not silently keep generating.

---

## Same keywords, different job

### llm-rpg (vossenwout)
https://github.com/vossenwout/llm-rpg

- Early experiment. **Battle scene only.** Model picks fight actions (Groq or Ollama). Sprite generation on the side.
- Not a long-play host.

### gamentic
https://github.com/hec-ovi/gamentic

- Browser dungeon: a **narrator plus a separate agent per character**, local images, TTS, Docker.
- Many model calls per moment. Closer to a cast of chatbots than one mouth on a stage.

**Take:** do not copy per-character agents onto a 16k local mouth.

### aisandboxgame
https://github.com/hayowei/aisandboxgame

- Static HTML/JS. You bring an API key. World cards, d20, hex map, NPC “cognition” in the browser.
- Lore and agents go **into** context. Zero backend means the tab *is* the host.

### ai-gamestudio
https://github.com/ackness/ai-gamestudio

- World in Markdown. Main model narrates; **plugin agents** do combat, inventory, pictures.
- Dual-model / plugin stack. Long sessions via a memory plugin that compresses.

**Take:** plugins are fine if they are code. Another LLM “plugin agent” is another mouth.

### re-sacrifice
https://github.com/krittintrs/re-sacrifice

- University 2D top-down RPG: turn combat in the engine, LLM for conversation.
- A finished *game*, not a reusable host.

### WorldForge

The name is used for several unrelated things:

- A **0-star** Chinese text-adventure (`vnpng/WorldForge`)
- A **CVPR** paper on 3D/4D video from diffusion models
- Robotics / world-model planning (`worldforge-ai`)

Not a sibling until someone means a specific URL.

### ai-wuxia-novel-rpg (and similar “genre + dice” repos)

Wuxia (or any genre) plus dice plus “LLM as GM.” Flavour is play. Dice in code is the only method worth noticing — and open-tabletop-gm already does that more clearly.

---

## Patterns that show up again and again

| They do this | Usually means |
|---|---|
| “LLM as Game Master” | The model owns plot, NPCs, and often dice |
| Markdown / JSON world on disk | Good — unless it all gets poured into the prompt |
| One agent per NPC | More calls, more loops on a small local model |
| Structured tags / JSON from the model | Useful **if the host validates** and discards junk |
| Summarise old chat | Necessary on 8–16k; do not triple-pack the last scene |
| Images + TTS | Product, not stage management |

## What this repo is doing instead

The model is the **speaker**. The program **looks at the reply**: loops, echoing the player, HUD dumps, safety locks that eat ordinary play (birth, eggs). The map of rooms stays on disk. The prompt only needs this room.

We are not a D&D engine, a 2D client, or a multi-agent cast.

## Do not copy into a private campaign tree

Combat plugins, sprite pipelines, world-card generators, and other people’s lore. Those are their games.
