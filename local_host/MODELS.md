# Models (bring your own GGUF)

This early-access host **does not ship weights**. Download a GGUF yourself, put it in `models/`, then serve it.

**Hardware note (Fedora):** mid/large GGUFs want a CUDA GPU with enough VRAM. 24B Q5 ≈ 16 GB at 16k context. 12B Q5 is lighter. CPU-only is fine for tiny tests and slow.

## Recommended starting points

| Alias | Size | Role | Hugging Face (page) | Example direct GGUF |
|---|---|---|---|---|
| **cydonia** (default vibe) | ~24B Q5 | Long adventure / literate RP | [Cydonia 24B v4.3 GGUF](https://huggingface.co/bartowski/TheDrummer_Cydonia-24B-v4.3-GGUF) | pick a `Q5_K_M` on that page |
| magidonia | ~24B Q5 | Cydonia sibling, often stronger RP | [Magidonia 24B v4.3 GGUF](https://huggingface.co/bartowski/TheDrummer_Magidonia-24B-v4.3-GGUF) | [Q5_K_M](https://huggingface.co/bartowski/TheDrummer_Magidonia-24B-v4.3-GGUF/resolve/main/TheDrummer_Magidonia-24B-v4.3-Q5_K_M.gguf) |
| dolphin | ~24B Q4 | Lower-refusal / darker | [Dolphin 3.0 R1 Mistral 24B GGUF](https://huggingface.co/bartowski/cognitivecomputations_Dolphin3.0-R1-Mistral-24B-GGUF) | [Q4_K_M](https://huggingface.co/bartowski/cognitivecomputations_Dolphin3.0-R1-Mistral-24B-GGUF/resolve/main/cognitivecomputations_Dolphin3.0-R1-Mistral-24B-Q4_K_M.gguf) |
| rocinante | ~12B Q5 | Dark adventure, faster | [Rocinante X 12B GGUF](https://huggingface.co/bartowski/TheDrummer_Rocinante-X-12B-v1-GGUF) | [Q5_K_M](https://huggingface.co/bartowski/TheDrummer_Rocinante-X-12B-v1-GGUF/resolve/main/TheDrummer_Rocinante-X-12B-v1-Q5_K_M.gguf) |
| unslop | ~12B Q5 | Adventure, less purple | [UnslopNemo 12B v3 GGUF](https://huggingface.co/mradermacher/UnslopNemo-12B-v3-GGUF) | [Q5_K_M](https://huggingface.co/mradermacher/UnslopNemo-12B-v3-GGUF/resolve/main/UnslopNemo-12B-v3.Q5_K_M.gguf) |

Also useful:

- KoboldCpp releases: https://github.com/LostRuins/koboldcpp/releases
- llama.cpp server: https://github.com/ggerganov/llama.cpp
- HF GGUF search: https://huggingface.co/models?library=gguf

## Fetch helper

```bash
./scripts/fetch_model.sh magidonia
```

## Rules of the road

- **18+.** Adult fiction is allowed. Sexual content involving minors is banned in the host prompt and must stay banned in your weights/settings.
- One GGUF loaded at a time.
- Do not commit `models/*.gguf` to git.
