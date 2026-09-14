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

---

## From GitHub search `llm rpg game`

That search is mostly name collisions and empty student repos. The top hit by stars is **RPG-DiffusionMaster** — an image paper, not a game. Below are the ones that actually state a method.

### ckopsa/llm-rpg
https://github.com/ckopsa/llm-rpg

- **Everything is data.** A game is one JSON file (maps, tiles, flags). The engine **validates** it and simulates it the same way for a human in a browser and for an AI player over MCP.
- The model **plays** a real engine (move, interact) and can **build** games with a forge that re-validates after every edit. Deterministic replay: same seed + actions = same run.
- Playtest bots: script a win, or BFS-explore to find unreachable maps.

**Take:** the program is the world. The LLM is a player or an author, not the physics. Closest “host is the stage” on this search — but for a 2D grid, not a spoken scene.

### agentRPG-engine
https://github.com/ivan-markov-666/agentRPG-engine

- File-first: quests, areas, capabilities as **JSON/Markdown**. No game server.
- A **validator CLI** (`npm run validate`) is the gate: missing files, orphan quests, short descriptions, schema ranges. Telemetry on how often the gate fails.
- The LLM is still the GM; the files are the contract it is supposed to obey.

**Take:** a cheap validator before (and after) the model speaks. Same idea as host tests. Their schema is D&D-quest shaped; do not import it.

### RPGBox
https://github.com/sleepydeer666/RPGBox

- Phone/PC **Galgame** client: narration, then **clickable options** to advance. Auto-summarise plot and character history. Rollback last turn. OpenAI-shaped HTTP.
- They say it is for **short** unit stories, not long tightly-linked plots. For those they point at SillyTavern.

**Take:** options constrain the next beat (less free prose to loop). Auto-summarise is memory, not scoring the reply. Fine for vignettes; not a long local sitting.

### BabelAcademy
https://github.com/JLYANG1900/BabelAcademy

- Gemini-powered demo of a **SillyTavern character card**. Cloud GM, not a host.

### mediacutlet/llm-rpg and other `llm-rpg` forks

Ollama chat loops, often a single HTML file. No reply scoring.

### Shanks-xcoder/LLM_RPG_game

Bound to Google **Concordia** (multi-agent social sim). Many agents, not one mouth.

### LyndonArmitage/rpg-player

LLMs as **players** for a human GM to practise on. The model is not the world.

### DJFiya/llm-rpg

Procedural world from your decisions. Generation-first. Easy to forget who is where.

---

## What this repo is doing instead

The model is the **speaker**. The program **looks at the reply**: loops, echoing the player, HUD dumps, safety locks that eat ordinary play (birth, eggs). The map of rooms stays on disk. The prompt only needs this room.

We are not a D&D engine, a 2D client, or a multi-agent cast.

## Do not copy into a private campaign tree

Combat plugins, sprite pipelines, world-card generators, and other people’s lore. Those are their games.
