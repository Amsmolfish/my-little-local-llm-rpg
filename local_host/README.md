# Chronostasis — early-access local host (toy)

**Experimental.** Aimed at Fedora Linux. Adult (18+) text-RPG host that talks to a **local** OpenAI-compatible runner (KoboldCpp by default).

- No model weights in git
- No grok.com / grok live prototype
- No private campaign bible — only a tiny demo hour

The model is the actor. This script is a thin stage: packs a small demo, sends your line, prints the beat.

## Fedora quick start

```bash
sudo dnf install -y python3 curl

cd local_host
./scripts/fetch_koboldcpp.sh
./scripts/fetch_model.sh magidonia   # or see MODELS.md

# terminal A
./scripts/serve_kobold.sh

# terminal B
python3 chronostasis_ea.py
```

Already running a local OpenAI-compatible server?

```bash
python3 chronostasis_ea.py --http http://127.0.0.1:8080/v1
```

## What ships

| Path | Purpose |
|---|---|
| `chronostasis_ea.py` | REPL host (Python stdlib only) |
| `demo_play/` | Tiny counting-house starter |
| `MODELS.md` | Hugging Face pages + direct GGUF links |
| `scripts/fetch_model.sh` | Resume-safe GGUF download → `models/` |
| `scripts/fetch_koboldcpp.sh` | Download KoboldCpp Linux binary → `bin/` |
| `scripts/serve_kobold.sh` | Launch KoboldCpp on `127.0.0.1:8080` |

`models/` and `bin/` are gitignored.

## NVIDIA / Fedora

KoboldCpp’s CUDA build expects working NVIDIA drivers (`nvidia-smi`). CPU-only is possible with other runners; this toy’s default scripts assume a GPU box.

## Safety

- 18+ only
- No sexual content involving minors (banned in the demo law pack; keep it banned in your runner)
- Binds to localhost by default

## Status

Early access. Rough edges expected. The parent repo’s `src/` method library is the longer spine; this folder is the **runnable toy** so people can try a local loop without the private Kingston tree or a grok.com prototype.
