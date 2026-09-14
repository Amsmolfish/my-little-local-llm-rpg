# My Little Local LLM RPG

**The model is the actor. The host is the stage.**

This is a method note for running a *local* language model as the mouth of a text RPG — not a dump of a private campaign, and not another prompt pack.

If you are wiring Kobold, llama.cpp, or a home host around a 12–32B model with a 8–16k window, this is for you.

## The claim

Score the actor **outside** the model. Do not sermon it.

Thicker system prompts make small mouths worse. Eight thousand banned phrases make them bland. The useful work is a thin boot plus **0/1 tests on the reply**: did the mouth leave play, recast the player, dump HUD, loop, or eat a world-rule with a safety lock?

That stance is borrowed, not invented: Holtzman (don’t keep decoding), nucleus + DRY in Kobold, Left 4 Dead’s director, Dwarf Fortress histfigs, PbtA “when they look at you, one move.” Almost nobody implements it as a **host**, so people keep fighting the model with more lore in context.

## Engine, not the play

A miss that would still fire on a **new** game in another land is **circuit** (your Python, your packer). This hour’s names, this plaza, this sitting’s sentence is **salvage** (the save slot). Do not fold salvage into the engine. Comments and tests use clerks and doors, not your NPCs.

## Two memories

| Layer | Job |
|---|---|
| **Mouth (context)** | This look. Who is **here**. One room. |
| **Harness (disk)** | Rooms visited, who was last there, clocks off-stage. Keyed inject of the current room only. |

A 16k window cannot hold a growing map. If you fly away and the last look still names the child, she “follows.” That is not a missing model. That is packing.

Pack the last look **once**, compressed. Do not feed hour-tape + last-beat file + the live chat as three copies of the same scene.

## Faults we treat as families

Not a taxonomy for its own sake. A repair list. One class until a wrap says gone.

| Family | What you see | Host job |
|---|---|---|
| **Degeneration** | Loops, paraphrase sludge, filling the box until the token cap | Abort. Cut the loop. Do **not** continue-from-last-words into a full box. |
| **Slop / echo** | Recites the player’s quotes; “repeats your words”; writes `"Yes," you resonate` | Retry once. Unmarked action may push a reaction. Do not 8000-ban content words. |
| **Mode-bleed / HUD** | `**Name:**` sheets, `Name (11)` counts, `**Hour so far:**`, markdown field lists | **Strip** the HUD, keep the room. Don’t hold the whole look. |
| **Overfilter** | A lock eats world-rule: birth, eggs, a nickname, English `forrest` | Same family as underfilter. World-rule must stay play. Test that on every host-test run. |
| **Safety-fidelity** | Intimacy with a minor refuses. Obstetrics, clutch, hatch, adult pregnancy are **play** | Do not thin the child lock. Do not treat the word `newborn` as always-block. |
| **State-miss** | Frame key `mountain` overwrites a real place; people mint from English (`Young`, `Someone`) | A scenery keyword is ASCII, not the room. Harvest working names, not sentence-start adjectives. |

**Overfilter is routine.** If your tests only ask “did the refuse fire?” you will ship a host that cannot give birth, lay eggs, or say “the girl” for an adult.

## Compound orders

A player turn with three I/we acts is a **sequence**, not a bag of scenes.

Wrong graph: generate a full scene per act → concatenate → “keep every implement” until the box is full. That is Holtzman plus five GM restages.

Right graph: one short **beat list** (not a scene) → prune → **one scene** in order. Two GPU calls, not four to six. The notes are never shown.

The live ASCII box is a **cap**, not a quota. Empty rows are unused padding, not a request to loop.

## What we will not do

- Thicken boot to name this hour’s people
- Ban “protocol,” “cultural context,” “throughout session”
- LLM-as-judge polish
- Parallel notes on one GPU
- Publish a private campaign, save slots, or GGUF paths

## Repo layout

```
README.md          this note
docs/              short expansions (faults, overfilter, rooms)
LICENSE            MIT
```

Generic scorers and clerk/door tests can land here as they are stripped of a private tree. Until then, the method is the product.

## Updates

This repo is updated when a **conclusion** sticks (standing advice), not after every sitting. If you are following along: watch commits, not a livestream of play.

## License

Code and this note: MIT. Use it. Attribute if you want; steal the stance either way.
