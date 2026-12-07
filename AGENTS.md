# For agents

This is a fork of [xikhar/papercraft](https://github.com/xikhar/papercraft) (MIT) with what two finished films taught
it. The skill lives in `skills/papercraft/`. Install it by copying that folder into your agent's skills folder
(for Claude Code: `~/.claude/skills/papercraft`).

Read in this order:

1. `skills/papercraft/SKILL.md`, all of it, before any code. It routes you to the references your build needs; read
   every one it names for your path.
2. For a film, trailer or Short: `skills/papercraft/references/film-bar.md` (the bar a first cut must meet and the
   check before you show it), then `references/formats.md` sections 1 and 3a (stage and shoot in the delivery shape
   from the shot plan on, distances from `fitShot()`).
3. `MODELS.md` for the local models the films used: printed pieces, voices, word checks, music and sound, with the
   settings and memory limits that worked.

What this fork adds to upstream:

- `references/film-bar.md`: generated prop sheets and cast, a shot plan with every column filled, glow without
  bloom, camera and framing, strobe limits, and the check list before a cut is shown.
- `scripts/film_audit.py`: audits a rendered film shot by shot (void and flicker gates, contact sheets in the film's
  own shape). Needs ffmpeg, numpy and Pillow.
- `references/formats.md` section 3a: a 9:16 Short is staged tall from the plan on, never a 16:9 film cropped.
- `assets/lib/paper-motion.js`: `fitShot()` (camera distance for a subject in the real output frame) and
  `blocksView()` (hide scenery on the line of sight in low shots).
- `SKILL.md` and `references/image-gen.md`: films print their pieces from an image tool by default when one is
  available.

Rules the films paid for:

- The first cut you show is the one that counts. Run `film_audit.py` and read every contact sheet before anyone sees
  a frame.
- When a look is rejected, rebuild the sets from new assets; do not patch the old ones.
- Run one large model at a time and never let a job page the system disk (`MODELS.md`).
