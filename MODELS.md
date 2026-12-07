# Local models for papercraft films

The papercraft skill builds and renders everything in code. A film that should look like a real paper diorama also
needs printed pieces, voices, music and sound. These are the local models that made two films with this fork,
*The Cardboard Job* (a 67.5 s heist trailer, 16:9, 60 fps) and *Paper Town* (a 73.6 s YouTube Short, 9:16).

Everything ran on one PC: an RTX 5060 Ti 16 GB and 61.5 GB RAM, Windows 11. Times and memory numbers below are from
that machine (November and December 2026). None of these models is required: the skill falls back to procedural
prints when no image tool is available (`skills/papercraft/references/image-gen.md`).

## Pipeline

| Stage | Model or tool | Output |
|---|---|---|
| Prop sheets, wall prints, cast | MiniMax-H3-Image | 12 props a sheet on #00FF00, cut with `scripts/extract_cutouts.py`; puppets drawn from scratch |
| Puppet rig parts | Ming-Image-0.2-Design-Layer | one pose split into head, body, arms, tail layers |
| Reference voices | Booth (voice design) | a neutral 10-20 s read per character |
| Voice lines | Drama 3 | every line, cloned from the reference voice, 2 seeds a line |
| Word check and timings | Bark 3.0 Pro | transcript and word times of every take |
| Score | YuE2 3B + two LoRAs | an instrumental bed, cut at bar lines |
| Paper sounds | earshot + `assets/lib/paper-sound.js` | flaps, hits, whooshes on picture cues |
| Build, render, audit | this skill | `scripts/capture.py`, then `scripts/film_audit.py` |

## Hard rules

- **One GPU model at a time.** H3-Image (about 37 GB of weights) and Drama 3 (35 GB in RAM) do not fit together in
  64 GB. Queue the jobs and stop each server when its job ends.
- **Check free RAM before a big job, and never let it page.** If the OS pages hard (thousands of pages a second),
  cancel the job and make it fit (a smaller quant, one job at a time). Paging wears out the system SSD and freezes
  the machine.
- **Check every voice take with speech-to-text** before it goes into the mix. A dropped or swapped word is the first
  thing a viewer hears.

## MiniMax-H3-Image

Text to image and edits with up to 16 reference pictures, 4-20 MP.

- Source: https://huggingface.co/Comfy-Org/MiniMax-H3-Image
- Files: DiT `minimax_h3_image_pruned_int8_convrot.safetensors` (21 GB; "pruned" only precomputes the AdaLN
  branches, it is not lossy), text encoder `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (15.7 GB, a Qwen3-VL-32B),
  VAE `minimax_h3_image_vae_fp16.safetensors`. Put the DiT on the fastest disk you have: loaded from a hard disk it
  reloads every run (284 s against 54 s).
- Runs in: ComfyUI 0.45 or newer, built-in nodes only (UNETLoader, CLIPLoader type `minimax`,
  MiniMaxH3ImageConditioning).
- Licence: MiniMax-H3-Image Community License. Commercial use needs MiniMax's written OK past USD 1M annual revenue or
  when it powers a hosted service; commercial products show "MiniMax-H3-Image" in their UI.

Settings:

- Distilled: 6 steps, cfg 1, no negative prompt. Say what is absent in the prompt itself ("the image contains no
  text, letters or numbers").
- Sampler: plain euler (scheduler simple) for paper prop sheets and sets. SamplerLCM with s_noise 0.9 gives cleaner
  faces on photos of people, but it also cleans the wear and grime off paper, walls and floors.
- Size: never below 4 MP (it goes soft; MiniMax's own code draws on a 4 MP canvas at least). Prop sheets at 8 MP
  16:9, finals at 16 MP. About 1 min an image warm at 16 MP, 25-50 s at 4 MP.
- Prompts: a complete English description of the finished image, in flowing paragraphs: what it is and what it is
  for, then layout and counts with positions, then style as visible detail (material, light, print). No quality words
  ("stunning", "8k"). Quote every word that should appear. Counts drift ("three" gave five): name each item by
  position. The prop-sheet craft paragraph that reads as card rather than felt, clay or a sticker is in
  `skills/papercraft/references/film-bar.md` section 2.
- Same prompt and seed give the same image; render 2 seeds for each cast member and keep the better one.
- Do not restyle an existing drawing into paper with an edit or a style LoRA: both kept the line art, and the cast
  read as glossy cartoon stickers. Draw the cast new.

## Ming-Image-0.2-Design-Layer

Splits one flat picture into a composite plus 1-12 transparent RGBA layers. The films used it to cut a full puppet
pose into rig parts.

- Source: https://huggingface.co/inclusionAI/Ming-Image-0.2-Design-Layer (MIT)
- What ran here: a local Q8_0 GGUF conversion (DiT 6.5 GB, text encoder 19.3 GB: Ling-mini-2.0 MoE + Qwen2.5-VL
  vision tower) in a stable-diffusion.cpp fork with `--layers N --offload-to-cpu`. The official repo's own inference
  code works too.
- Write a spec of what goes on each layer ("layer 1: the head with hair; layer 2: the body..."). A spec gives much
  cleaner layers than a bare layer count. The default bucket is 512 px; 1024 also works.
- Without it, cut the parts by hand from the puppet's alpha.

## Booth (reference voices)

- Source: https://github.com/stepupgaming/booth (free, open source, Windows, NVIDIA GPU; ZONOS3-Mini, with Claude
  support).
- Design one voice per character and record a **neutral** 10-20 s read as the clone reference. Acting goes in the
  Drama 3 prompt, not in the reference: an emotional reference bakes one mood into every line.

## Drama 3

Expressive multi-speaker text to speech and voice cloning, 44.1 kHz.

- Source: https://huggingface.co/fishaudio/drama-3 (the Oct 29 2026 weights)
- Files: backbone `drama-3-Q8_0.gguf` from https://huggingface.co/ggml-org/drama-3-GGUF (34.4 GiB, near lossless);
  mmproj `mmproj-drama3-q8_0.gguf` from https://huggingface.co/LattifAI/Drama-3-GGUF (has the codec encoder, which
  cloning needs; the ggml-org BF16 mmproj does not).
- Runs in: llama.cpp, `llama-tts` for one take or `llama-server` `/tts` for many lines on one load. Flags:
  `--fit on -fitt 4096 -lm none`. mmap or a smaller VRAM reserve were 3-6x slower.
- Memory: the process holds about 35 GB within seconds of starting. Start it only with about 36 GB RAM free and
  44 GB free commit.
- Speed: about 1.2x real time plain, 0.4-0.65x when cloning (the reference is re-encoded on every request, about
  0.4 s per second of reference). About 60-90 s to load.
- Hard cap: every take ends at 4096 positions (prompt + frames, about 2 min), silently mid-word, even with a bigger
  context. Keep each request under about 60 s of audio and stitch at sentence ends.
- Licence: Fish Audio's licence; a credit line is required, use is allowed under USD 500k revenue, and its output
  must never be used to train or distil a model.

Prompting:

- One director's note per sentence, in `[ ]` right before the words: `[terrified, voice trembling, fast and hushed]`,
  `[cold fury, spitting each word]`. Analytic labels (`[Unmistakable anger; hard consonants]`) and lone words
  (`[sad]`, `[happy]`) come out flat.
- Change the note from sentence to sentence; three sentences on one note sound flat.
- Sounds that work: `[laughing]`, `[sighs]`, `[groans]`, `[yawns]`, `[coughs]`, `[clears throat]`, `[pause]`;
  scoped `<slow>...</slow>`, `<shout>...</shout>`. Ignored: `[gasps]`, `[sniffs]`, `[screams]`, `[hesitates]`.
  Wrong: `[crying]` comes out as laughing.
- Speakers: `<|speaker:0|>` .. `<|speaker:15|>`; a clone is speaker 0. Clone with the reference clip and its exact
  words.
- Seed picks the take (sampling is fixed at temp 1.0, top-p 0.9). Render 2 seeds a line, pick by ear, and re-roll the
  wrong ones. Never pick acted takes by a quality score such as UTMOS: it rewards calm reads.

## Bark 3.0 Pro

Speech to text (English, Parakeet based), used for every word check and the word times that place cuts and cues.

- Source: https://huggingface.co/ConwayResearch/Underdog-Bark-3.0-Pro (1.25 GB, full precision, the most accurate of
  the four Bark 3.0 builds)
- Licence: CC-BY-4.0, credit Conway Research.
- Check: the transcript of each take against the script, word by word. Re-render any take with a wrong word.

## YuE2 3B (music)

- Source: https://huggingface.co/m-a-p/YuE2-3B and https://huggingface.co/m-a-p/YuE2-Vae. Check the model cards
  for the licence.
- The films used two LoRAs, merged into the weights before generating: an instrumental chain-of-thought LoRA on the
  AR stage and a "real audio" joint LoRA on the NAR stage. The stock YuE2 pipeline does not load LoRAs; merge them
  into the weights first. Their public source is not recorded here.
- The Cardboard Job's score: 120 BPM, D minor, cut at bar lines. Paper Town reused it with a hard stop under one story
  beat.
- A royalty-free track is a fair alternative when the generated bed does not fit.

## earshot (sound)

- Source: https://github.com/Leonxlnx/earshot
- `earshot sfx` / `earshot kit` render takes from its bank aimed at a cue (duration, apex, pitch). The films took
  their impacts and whooshes from it, and paper foley from `assets/lib/paper-sound.js`.
- An agent cannot hear: use its `timeline`, `measure` (LUFS, true peak) and `critique` on the final mix before
  calling it done.

## Render and deliver

- Stills of every shot at its film time: `python skills/papercraft/scripts/capture.py <project> time=12.5 --size reel`.
- Full render: `capture.py <project> video=<seconds>,<fps>` (or `timeline=`), then mux the mix with ffmpeg.
- Audit: `python skills/papercraft/scripts/film_audit.py out/film.mp4 --cuts <the SHOTS list>`, then read every
  contact sheet against `film-bar.md` section 8.
- A phone copy under 10 MB: two-pass H.264 at 720x1280 (or 1280x720), about 900-1000 kb/s.
