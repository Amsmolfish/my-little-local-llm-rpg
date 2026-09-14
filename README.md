# My Little Local LLM RPG

You have a language model on your machine. You want it to *play* — not chat about playing, not dump a wiki, not freeze when someone gives birth.

This note is how we host that. The model talks. Your program is the stage manager. You do not fix bad output by stuffing a bigger lecture into the system prompt. Small models get worse when you do that.

## What goes wrong

The model repeats itself until the context fills up. It quotes you back as if an NPC said it. It writes `"Yes," you say` and steals your line. It pastes a character sheet or `**Hour so far:**` into the scene. It treats “mountain” as the name of the room because the window title said mountain. It bans the word `newborn`, so a normal birth never happens. It keeps last scene’s people in the prompt, so they follow you when you fly away.

None of that is “the model is dumb.” It is the host feeding the model the wrong things, or scoring the reply too late, or scoring it so harshly that ordinary play dies.

## What to do instead

Keep the system prompt short.

After each reply, **look at the text in code**:

- Same phrase looping? Cut it. Do not ask the model to “continue from the last words” — that feeds the loop.
- Did it repeat your quoted speech, or say it was repeating you? Try once more. If it still does, keep the action and stop.
- Character sheets, `Name (11)` lists, `**Hour so far:**`? Strip that tail. Keep the scene. Do not throw the whole beat away.
- Safety lock: refuse sex with a child. Do **not** refuse birth, eggs, pregnancy, or calling an adult “the girl.” If your tests only check that the lock fired, you will ship a game that cannot have a baby.

Put this hour’s NPCs in the **save**. Put rules that would still matter in a brand-new game in the **program**. Do not hard-code this afternoon’s names into the engine.

## Memory: two places, not one prompt

The model only needs **this room, this moment, who is standing here**.

The map — rooms you have been to, who you left behind — lives in a small file on disk. When you walk, you change “here.” You do not pour the whole map into the 8k or 16k window.

Do not pack the last scene three times (notes file + last-beat file + the chat). One short last look is enough.

A keyword like `forest` or `mountain` can decorate the UI. It is not the place. “A lava-tube mouth, heat still in the rock” is a place.

## Long player turns

If you type three actions in one go, do not generate three full scenes and glue them. That restages the room three times and then loops.

Write a short ordered list of what happens. Then write **one** scene. Two model calls, not six. Stop when the turn is done. Empty space in a tall terminal is empty space, not an invitation to keep talking.

## What this repo is

This is not a game you launch. It is how to *host* a local model as the speaker of a text RPG. There is no official backend. Bring Kobold, llama.cpp, Ollama, whatever speaks HTTP. Campaign files stay on your machine.

A public method note, plus a few checkers in `src/stage.py` (echo, loops, HUD strip, birth vs child-sex, “mountain” is not a room). Tests use a clerk and a door. MIT license. No saves, no model files, no private campaign.

```
python3 tests/test_stage.py
```

If you want to follow along: watch commits. We update when a lesson sticks, not after every session.

A short list of how other public “LLM RPG” repos actually work (and what not to clone) is in [docs/other-hosts.md](docs/other-hosts.md).
