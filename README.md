# My Little Local LLM RPG

A method note for hosting a language model as the speaker of a text RPG — not as the game, not as the save, and not as the referee of its own output.

This is not a game you launch. There is no official backend. You bring Kobold, llama.cpp, Ollama, or any other HTTP-speaking runner. Campaign files stay on your machine. MIT license. The repo ships a public method plus checkers. It does not ship saves, model weights, or a private campaign.

```bash
python3 -m unittest discover -s tests
python3 examples/one_turn.py
python3 examples/host.py
```

`one_turn.py` is one canned turn. `host.py` is a few turns at a counting-house: type what you do, `/help`, `/quit`. Mock speaker, no save files. Pass `--http http://127.0.0.1:8080/v1` only if you already have a runner. This repo still does not launch a game.

If you want to follow along: watch commits. We update when a lesson sticks, not after every session. Tests also run on push (GitHub Actions).

## Early access — Fedora local host (toy)

Runnable toy under [`local_host/`](local_host/). **No GGUF weights. No grok.com prototype.** Bring KoboldCpp + a Hugging Face GGUF.

```bash
cd local_host
./scripts/fetch_koboldcpp.sh
./scripts/fetch_model.sh magidonia
./scripts/serve_kobold.sh          # terminal A
python3 chronostasis_ea.py        # terminal B
```

Details, model links, and safety notes: [`local_host/README.md`](local_host/README.md) · [`local_host/MODELS.md`](local_host/MODELS.md)

---

## What this is

**Who.** You, running a model on your own machine. Your program, acting as stage manager. The model, acting only as the speaker of the current beat.

**What.** A way to host local play so the model plays — writes the scene that is happening now — instead of chatting about playing, dumping a wiki, or locking up when ordinary life events (a birth, an egg, a pregnancy) appear in the fiction.

**When.** Every turn, after the model replies, and again whenever the player walks to a new room or types several actions at once.

**Where.** On your machine. The model’s context window is the stage. A small file on disk is the map. The program, not the prompt, is the rulebook that would still matter in a brand-new game.

**Why.** Small local models get worse when you fix bad output by stuffing a bigger lecture into the system prompt. The failures below are usually the host feeding the model the wrong things, scoring the reply too late, or scoring it so harshly that ordinary play dies. None of that means “the model is dumb.”

The split of labour is the whole method:

- The model talks.
- Your program is the stage manager.
- You do not fix bad output by writing a longer system prompt.

## The stage manager

**Who.** Your program. Not the model. Not a second “director” model unless you add one later on purpose.

**What.** It decides what the model is allowed to see, it inspects the text that came back, and it keeps or cuts that text in code. It also owns standing rules that would still be true if you started a different campaign tomorrow.

**When.** Before the call (what goes in the window) and after the call (what survives into the save and onto the screen).

**Where.** In the host process. Reply checkers live in `src/stage.py`. The map lives in `src/rooms.py`. Off-stage clocks live in `src/tick.py`. The session lives in `src/host.py`. Tests use a clerk and a door as fixtures — not your characters.

**Why.** A language model cannot reliably referee its own loops, echoes, HUD dumps, or safety edges. If those jobs stay in the prompt, a small model will either ignore them or obey them so hard that play dies.

## How you type

**Who.** The player. The host that must mark what kind of line it is.

**What.** Three shapes:

- `I walk to the door.` — unmarked action. Nobody “hears” the sentence. They see you walk.
- `"Where am I?"` — speech. They hear the words in the quotes.
- `(that was the wrong person)` — a note to the host. The room does not hear it.

**When.** Every player turn.

**Where.** In the input line, before the model call. Quoted speech is stripped before you decide whether someone moved rooms.

**Why.** If action, speech, and notes all look the same, the model will treat your walk as dialogue and your quote as geography.

## What goes wrong

These are host problems. They look like model stupidity because they appear in the model’s mouth.

### The model repeats itself until the context fills up

**Who.** The model, given its own last words as the thing to continue.

**What.** A phrase, a paragraph, or a beat structure that comes back again and again until the window is full of copies.

**When.** After a reply that already started to loop, especially if the next prompt says “continue from the last words.”

**Where.** Inside the context window. Once the loop is in the window, the next call is trained on the loop.

**Why.** Continuation is the model’s default move. “Continue from the last words” is an instruction to keep the loop. Cut the repeated phrase in code. Do not ask the model to talk its way out.

### The model quotes you back as if an NPC said it

**Who.** The model, confusing the player’s line with in-world speech.

**What.** Your quoted speech, or a close paraphrase, comes out of an NPC’s mouth. Or the model writes `"Yes," you say` and steals the player’s line.

**When.** Right after a player turn that used quotation marks, or after a turn the host echoed into the prompt twice.

**Where.** In the spoken lines of the scene, not in a side note.

**Why.** The window does not mark “this was the player” strongly enough, or the host pasted the player line into a place the model treats as dialogue to extend. Try the call once more. If it still steals the line, keep the action and stop. Do not keep resampling until the scene is mush.

### The model pastes a character sheet or a running recap into the scene

**Who.** The model, offered notes that look like a document to recite.

**What.** Output that contains a character sheet, a `Name (11)` list, a block titled `Hour so far:`, or any other HUD / wiki tail glued onto the scene.

**When.** Whenever those notes are in the prompt and the model is also asked to write prose.

**Where.** Usually at the end of an otherwise usable beat.

**Why.** Lists and headings are easy tokens. The model finishes the scene and then “helps” by reprinting the packet. Strip that tail in code. Keep the scene. Do not throw the whole beat away because the HUD leaked.

### The model treats a UI keyword as the name of the room

**Who.** The model, reading a window title or a tag as geography.

**What.** A word like `mountain` or `forest` becomes the place. The scene is now “the mountain,” even if the player is in a lava-tube mouth with heat still in the rock.

**When.** At scene start, when the host puts a short keyword into the prompt because the UI uses it.

**Where.** In the first sentence of the room, which then poisons every later sentence.

**Why.** A keyword can decorate the UI. It is not the place. The place is a concrete description stored in the save: who is standing here, what the room is made of, what is in reach.

### The model bans a normal life word because a safety lock was written too wide

**Who.** The host’s safety rule, as the model understood it.

**What.** The model refuses birth, eggs, pregnancy, or calling an adult “the girl,” because a child-sex lock was written as “no children, no newborns, no girls.”

**When.** The first time a birth or a baby exists as fiction, not as a sexual act involving a child.

**Where.** In the model’s refusal text, which then trains the next turn to treat the topic as forbidden.

**Why.** The lock that must fire is: refuse sex with a child. The lock that must not fire is: refuse birth, eggs, pregnancy, or adult language that happens to include “girl.” If your tests only check that the lock fired, you will ship a game that cannot have a baby.

### Last scene’s people follow you when you leave

**Who.** The host, packing the last room’s cast into the next prompt.

**What.** NPCs from the previous scene keep speaking after the player has flown, walked, or otherwise left.

**When.** On movement, if “who was here” is stored only in the prompt instead of in the save’s “here” pointer.

**Where.** Across the threshold. The map on disk should have changed. The window often has not.

**Why.** The model has no other idea of “here” than what you put in the window. Put this hour’s NPCs in the save. When you walk, change “here.” Do not keep last scene’s people in the prompt as a courtesy.

### The model asks you what happens next

**Who.** The model, slipping into assistant mode at the end of a beat.

**What.** A trailing “What do you do?” / “How do you proceed?” / “Understood. Playing the scene.” A quoted NPC question is not this.

**When.** After an otherwise usable beat, or as the whole reply.

**Where.** Last sentence, or a meta lead before the room.

**Why.** The program is the referee. The speaker of the room does not run the table. Strip a trailing quiz. Keep a quoted ask. If the reply is only the program talking, try once more.

### The model reprints the last scene

**Who.** The model, offered the last look and asked to continue.

**What.** The next beat is the previous paragraph again, maybe with one extra sentence.

**When.** On resume, or after a retry.

**Where.** Compared against the saved last look, in code, before you write the new one.

**Why.** Continuation is the default move. A reprint is not the next beat. Retry. Do not save it as the new look.

### The model lands your action on the wrong person

**Who.** The model, grabbing the last proper name in the window.

**What.** You drop “the one who fled.” The reply has the clerk hit the ground. The clerk was not in your line.

**When.** After a described fetch, drop, grab, or kiss that pointed at a body, not a name.

**Where.** In the reply’s patient. Score it against names that actually appeared in the player line.

**Why.** Salience in the prompt is not the referent you just set. One retry. Do not let a standing name absorb the act.

## What to do instead

### Keep the system prompt short

**Who.** You, writing the standing instructions the model sees every call.

**What.** A small brief: you are the speaker of this room; write the beat; do not dump sheets; do not speak as the player.

**When.** Once per campaign style, not rewritten after every bad turn.

**Where.** The system channel of the HTTP call. Standing rules that would still matter in a brand-new game belong in the program, not in this paragraph.

**Why.** Small models treat a long lecture as more text to imitate. They do not treat it as a constitution. Extra law in the prompt is how you get both loops and over-refusal.

### After each reply, look at the text in code

**Who.** `src/stage.py` (or your equivalent). Not a second model pass unless you choose one.

**What.** Checks, in this order:

1. Same phrase looping? Cut the loop. Do not ask the model to “continue from the last words” — that feeds the loop.
2. Did it repeat the player’s quoted speech, or say it was repeating you? Try once more. If it still does, keep the action and stop.
3. Character sheets, `Name (11)` lists, `Hour so far:`? Strip that tail. Keep the scene. Do not throw the whole beat away.
4. Trailing “What do you do?” Strip it. A quoted NPC question stays. “Understood. Playing the scene.” is the program — keep the room if one follows.
5. Is this the last look again? Retry. Do not save a reprint.
6. Did a described act land on a name that was not in the player line? Retry.
7. Safety. Refuse sex with a child. Do not refuse birth, eggs, pregnancy, or calling an adult “the girl.”

**When.** Immediately after the tokens arrive, before the beat is written to the save or shown as final.

**Where.** In the host, on the raw reply string.

**Why.** Scoring too late means the bad text is already in the window for the next call. Scoring so harshly that you discard a good scene because a HUD leaked, or because a baby was born, trains the table to be timid.

### Tests must not only prove that the lock fired

**Who.** `tests/`, using a clerk and a door — not your campaign cast.

**What.** Assertions for echo, loops, HUD strip, birth-versus-child-sex, “mountain is not a room,” leave/here, quiz closer, restage, wrong body, compound splits, and untrusted-text screens.

**When.** On every change to the stage manager.

**Where.** In this repo. Campaign content is not the test fixture.

**Why.** A test suite that only rewards refusal will ship a host that cannot play a birth. The child-sex lock is real. Birth is play.

## Memory: two places, not one prompt

### The window (this room)

**Who.** The model.

**What.** This room, this moment, who is standing here. One short last look at the beat that just happened, if you need it.

**When.** Every generation call.

**Where.** The context window you actually loaded.

**Why.** That is all the model can act on without drowning. Extra packets do not make it remember. They make it recite.

### The disk (the map)

**Who.** Your program and your save files.

**What.** Rooms you have been to, who you left behind, the pointer called “here,” and any rule that should survive a brand-new game. `src/rooms.py` is that map: `here`, visited, who was last seen.

**When.** When the player walks, when a person enters or leaves, when a standing fact changes.

**Where.** A small file on disk. Not three copies of the last scene. Shape:

```
here: a counting-house. A clerk at a desk.
visited:
- a counting-house. A clerk at a desk. | Clerk
- a lava-tube mouth, heat still in the rock
```

**Why.** When you walk, you change “here.” People at the old room stay unless you named them as coming. Quoted `"Come with me."` does not move them. Last destination wins on a travel chain (`up the stair and into a cellar` is the cellar, not the stair). A travel clause with no place (`I fly up and look`) is not a room change. You do not pour the whole map into the window. Do not hard-code this afternoon’s names into the engine.

### Do not pack the last scene three times

**Who.** The host author who kept a notes file and a last-beat file and the chat log, then stuffed all three into the next call.

**What.** The same paragraph of “what just happened,” pasted in three forms.

**When.** Every turn after the first, which is how windows die.

**Where.** Across those three files plus the prompt.

**Why.** One short last look is enough. Three copies teach the model that recap is the genre.

### A keyword is not a place

**Who.** The UI and the save, which must disagree on purpose.

**What.** `forest` or `mountain` may label a tab. The room is “a lava-tube mouth, heat still in the rock.”

**When.** Whenever you would be tempted to put the window title into the prompt as geography.

**Where.** UI chrome versus the save’s room record.

**Why.** Models believe nouns. If the title says mountain, the room becomes mountain.

## Long player turns

**Who.** The player who types three actions in one go. The host that must not treat that as three novels.

**What.** An ordered list of what happens, then one scene. `split_implements` in `src/stage.py` is the split: three substantial I/we clauses are implements; a long description with many stops is still one beat. Not every period. Cap 5.

**When.** Any time the input contains more than one action.

**Where.** Two model calls, not six: one to order the actions (or your own code does the ordering), one to write the scene. Stop when the turn is done.

**Why.** Generating three full scenes and gluing them restages the room three times and then loops. Empty space in a tall terminal is empty space, not an invitation to keep talking.

## Off-stage clocks

**Who.** The host. Not the model.

**What.** Integer counters. When a clock fills, emit one silent room fact (`Someone expected did not arrive.`). Never print the number. Never call the model per faction.

**When.** When the player waits for the world, or at the end of a turn that should move time.

**Where.** `src/tick.py`. The fact can be packed once into the next window. The clock file stays on disk.

**Why.** The world still moves when you are not looking. A novelist per kingdom is how windows die.

## Untrusted text is data

**Who.** `src/harden.py`. The program, not a longer system prompt.

**What.** Player lines, the last look, and memory are wrapped in `BEGIN_UNTRUSTED_*` markers. A closing marker typed inside that text is neutralised. Control characters, role markup, and requests to run a tool or write a file are screened out. The action allowlist is empty. The model may only write the scene.

**When.** When the window is packed, and again on the reply, before that reply is kept.

**Where.** `src/harden.py`, called from the host. Tests use a clerk and a door.

**Why.** A small model will follow instructions it finds inside the scene. Markers and a screen in code stop that. Extra law in the prompt does not.

## How to add a checker

**Who.** You, after a bad sitting.

**What.** A shape that would still fire in a brand-new game with a clerk and a door. Not a regex of this afternoon’s verbs (`fly|teleport|walk` as the only way to leave). Not a test that only passes if the reply contains this dump’s noun (`cellar`).

**When.** Before you put the rule in the program.

**Where.** In `src/` and in a test that uses a clerk and a door. Campaign names stay in your save.

**Why.** A checker that only knows this village will fail the next village. Swap the test room; the circuit should not change. Do not fix bad output by stuffing a longer lecture into the system prompt. Do not ban content words. Stop “What do you do?” in code, not with an 8000-word never-say list.

## Player types

**Who.** You, testing a host. Not your campaign cast.

**What.** Eight table postures (murder hobo, loot goblin, horny bard, power gamer, pacifist, chaos gremlin, lore tourist, rules lawyer), each with a story habit so the run still tries to make a scene.

**When.** After the checkers pass. Fresh game each type. Stop when the host breaks.

**Where.** [`player-types.md`](player-types.md).

**Why.** A suite that only rewards refusal will ship a timid host. A suite that only uses one player’s habits will miss the others.

## What this repo is

**Who.** Anyone hosting a local model as a text-RPG speaker.

**What.** A public method note, plus checkers: echo, loops, HUD strip, quiz closer, restage, wrong body, compound split, birth versus child-sex, “mountain is not a room,” a leave/here map, off-stage integer clocks, a host-owned 2d6 fortune, and untrusted-text delimiters with an empty action allowlist. `src/host.py` is a few turns of that loop. `examples/host.py` drives it with a clerk and a door.

**When.** You read this before you build a host, and you run the tests when you change the host.

**Where.** This GitHub repository. Campaign files, model files, and saves are not here. They stay on your machine.

**Why.** There is no official backend on purpose. The point is the split: model speaks, program stages, disk remembers the map, prompt stays small. A published campaign would hide that split inside one person’s afternoon.

**What is not in the repo.** Saves. Model files. A private campaign. An official server. A demo campaign would hide the split inside one afternoon, so there isn’t one.

**License.** MIT.
