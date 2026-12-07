# The film bar: what a papercraft film needs on its first cut

Read this before the first frame of any film, trailer or Reel, after SKILL.md and before `motion.md` section 11.
It comes from one film, "The Cardboard Job" (a 67 s paper-mice heist trailer, 2026-12). Three cuts were made. The
owner rejected the first two and accepted the third. Every rule below is something the first two got wrong, or a bug
the owner had to point out. The aim is that the first cut you show is at least as good as that third cut, so the owner
never has to list your mistakes.

Contents: 0 Start from the thumbnail scene and the hook; 1 Why the demos look better; 2 Printed assets from an image
tool; 3 The cast; 4 Fill every shot (the shot plan); 5 Light: glow without bloom; 6 Camera and framing; 7 Rebuild,
don't patch; 8 The check before you show it; 9 What the two rejected cuts looked like

## 0. Start from the thumbnail scene and the hook

The second film, *Paper Town*, passed every gate here and still underperformed once posted: the hook was weak, and
some props and camera angles were boring or sloppy. So a Short is planned backwards, before any script or set:

1. **The thumbnail scene.** A Shorts thumbnail is not a poster with big words. It is a frame of the film itself, the
   picture that is the visual hook. Pitch every concept as that one frame first. Render it as a real still and build
   the opening shot around it.
2. **The triple hook, in the first 2-3 s.** A visual hook (the thumbnail scene, moving), an audio hook (a sound or a
   line that grabs) and a contextual hook (the viewer knows at once what this is and why to stay). All three, every
   film. If one is missing, the concept is not ready.
3. **A re-hook at 10-15 s.** A new question, twist or escalation before attention drops.
4. **The body, then the payoff**, or several payoffs, each one paying off something the hook or a re-hook opened.

Write these five lines (thumbnail scene, visual, audio, contextual hook, re-hook) above the shot plan of section 4.

## 1. Why the demos look better

The papercraft demos people share (the skill author's own "Paper Odyssey" credits "three.js + papercraft + fal")
are not code-only. They mount printed pieces from an image model, every one of them planned by a long, specific
brief. Procedural prints from `procedural-art.md` alone read as a tidy toy model: plain box houses, flat slabs of
colour, empty walls. A film needs the density of a real paper diorama in every shot, and code-drawn prints do not
get there in the time a film has.

So for a film, when an image tool is available, generated prints are the default (SKILL.md section 2 and
`image-gen.md` section 1 make this exception). The build is still paper: printed cards on hinges, cut edges,
contact shadows, the lens and the light of section 1. Only the ink on the cards comes from the image tool.

Write the long brief yourself: the shot plan of section 4 is it. A one-line idea per shot gives a sparse film.

## 2. Printed assets from an image tool

The films used MiniMax-H3-Image (setup and prompting in `MODELS.md` at the repo root). Use text-to-image, plain euler
(`lcm=false`: LCM cleans the wear off paper), 8 MP, seed 42, 16:9.

**Prop sheets.** Twelve props per sheet in a 3 x 4 grid, named cell by cell in reading order, on pure #00FF00. One
sheet per set or family (street furniture, townsfolk, facades, the bank front, the vault, a room, a desk), plus a
21:9 skyline strip for the back layer. That is 80-100 props for about 8 renders of a minute each. Every sheet prompt
is one subject paragraph (the set, then each cell) followed by the same craft paragraph, used word for word in the
accepted cut ("felt-like" here gave fibrous card, not felt):

```text
Every object is a real handmade papercraft model photographed in a studio, not a drawing: built from many separate
flat pieces of thin printed cardstock, about as thick as a cereal box, cut by hand with scissors and glued in
overlapping layers, with small folded tabs and little paper-strip details. The layering is easy to see: a thin dark
gap and a soft small shadow where one card overlaps another. Each card is printed with flat, slightly mottled matte
ink on coarse, fibrous, felt-like paper whose woolly fibre texture is visible everywhere, with fine printed patterns (wood grain,
brick, stripes, rivets, stitching, tiny dots) and gentle printed shading darker toward the edges of each piece. Every
cut edge shows the raw brown cardboard of the card's thickness as a thin warm brown rim. The objects are rich in
small parts and decoration, intricate like a museum diorama, yet still clearly paper. There are no black outlines and
no ink line art anywhere, no cartoon drawing, no gloss, no plastic, no clay and no smooth digital gradients. Soft
warm studio light from the upper left, everything sharp. The objects stand in front of a perfectly flat, evenly lit,
pure chroma-key green (#00FF00) paper backdrop that fills the whole frame, with no shadow on the backdrop and no
floor. Every object is separate, with a wide strip of green between neighbours and a wide margin of green around the
edge of the frame; no object touches another.
```

End the subject paragraph with "The signs and boards are blank; the image contains no text, letters or numbers"
unless a sign must read something, and then quote the exact words.

**Cut them.** `python scripts/extract_cutouts.py sheet.png --key auto --despill 2 --names a,b,c,... --sheet-preview
--out assets/props`. When two props touch and come out merged, paint a 6 px #00FF00 line between them on a copy of
the sheet and cut again. Look at `_preview.png` every time.

**Mount them** as `imageCard` sprites standing on hinges, sized in world units against the cast. Pass `glow:` masks
for flames, lit windows and lamps (section 5). Never mirror a piece that carries printed text or a sign: no random
`flip` on those.

**Whole-image prints** for what fills a wall or the back of a shot: a room's wallpaper, the hallway seen through a
door, a lineup wall, an envelope front, a plan on a table. Render them full frame (no key) and print them on a card
or a box face. A tiled print shows seams: render it once at the size it is seen, or tile it on a pattern with a
clean repeat and check the joins at 3x.

## 3. The cast

Draw every character from scratch with text-to-image as a layered cardstock puppet: blocky flat pieces glued in
layers, printed fibrous ink, raw brown cut edges, a simple printed folk-art face, no black outlines. One prompt per
character: who they are, the pose and three-quarter turn, each card with its colour in hex and its print, the face
as printed shapes, then a craft paragraph like the one in section 2 (a single puppet, a wide margin of green). Render
two seeds each and keep the better one.

What failed: restyling an existing drawing with an edit ("make this papercraft") and a papercraft LoRA both kept the
original line art, so the cast read as glossy cartoon stickers with black outlines. The owner rejected both. Make the
cast new; carry only names, colours and costume over from any earlier design.

Cut the puppet into parts (head, body, arms, tail) when it must move. `ming-image-layer` can split a full pose into
rig parts; otherwise cut the parts by hand from the alpha.

## 4. Fill every shot: the shot plan

Before any code, write a plan row for every shot and fill every column. This is the "long prompt" that the demos
had and a short brief does not. A column you cannot fill is a shot that will come out empty.

```text
SHOT  t       what happens (one line)                camera move and lens
FG    the big blurred pieces on the bottom or side edge (lamp posts, crates, a bench), 1-3
MID   the subject and the group around it: what stands within one piece-width of the cast, 6-15 props
BACK  what fills every pixel behind: facades, a skyline strip, wallpaper, shelves, a hallway print; never
      bare black, a flat card or plain ground
CROWD the extras and creatures in frame and what each one does
LIGHT the practicals in frame (lamps, fires, windows, candles) and where the glow falls; a dark wall gets a lamp
LIFE  what moves besides the cast (snow, steam, embers, a moth, a breathing cat)
TEXT  any words in frame and where they sit, checked at the first, middle and last frame of the shot
HERO  who the shot is about, the share of the frame height they fill (a close shot 40-70 %), and that no prop
      covers them
FRAME the delivery shape's staging for this shot (formats.md 3a): the subject's size, fitShot's distance and its
      `by`; at 9:16 the set above the cast, two-shots in depth, portrait paper, words inside 80 % of the width
```

Density that passed: 100-250 pieces in a wide, the cast filling the frame in close shots, groups of 4-8 different
props with at most three alike, and a back layer in every shot. Count from the plan before you build, and count
again in the frame.

## 5. Light: glow without bloom

The kit has no bloom pass. A night film without glow reads as dead cardboard. What worked:

- Every practical is three things: a glowing print (`glow:` mask on its `imageCard`), an `H.lamp` for the light it
  throws on its neighbours, and a soft additive halo sprite on top.
- Embers rising from fires: small bursts with negative gravity. Warm sparkle motes hanging in the air.
- `highlightBoost` about 1.2, so lit points turn into round bokeh inside the blur.
- Lamps on dark walls. A dark interior wall with no light on it reads as a black void.
- Glow masks: keep only the bright, saturated parts (flame, glass), then dilate and blur them a little. A raw
  threshold leaves speckle across the whole card.

## 6. Camera and framing

- **Every shot has a camera idea.** A reveal, a push in with a reason, a low hero angle, a match cut, a whip to the
  next beat. A safe medium shot with nothing happening to the frame is the "boring" the owner flagged in *Paper Town*.
  Write the idea in the shot's plan row; if you cannot name it, the shot has none.
- **Props are placed for the shot, not left where the set put them.** Re-dress each shot for its own composition:
  lead the eye to the hero, frame them, fill the corners. A prop half cut by the edge, floating, sunk into the ground
  or sitting at a random angle reads as sloppy. Check the blocking stills (first, middle and last frame of every shot)
  before animating anything.
- **Diorama wides.** High angle (pitch 50-64), a narrow sharp band (0.28-0.32 of the frame), max blur 20-24 px at
  1080. The strong tilt-shift sells the miniature. The street-level wide of the rejected cuts read as a game camera.
- **Close shots** fill the frame with the cast, in the delivery shape: at 9:16 the whole figure at 45-60 % of the
  height with the set above them, at 16:9 60-80 % on a third (`formats.md` 3a; distances from `fitShot`, never
  from another shape's numbers). Nothing stands in front of them.
- **Text** (titles, cards, signs) sits inside the frame at the first, middle and last frame of its shot, with margin.
  No letter is cut by an edge, and none overlaps a busy backdrop (move the backdrop or the text).
- **Other sets.** Each set lives in its own area of one world. Check what the camera sees past the set: the back of
  a skyline strip or another set's backdrop must not show through. Hide sets the shot does not use.
- **Cards seen edge-on** turn into slivers. Turn them toward the shot's camera or swap them for crosses.
- **A shot opens on its subject.** Whatever slides, folds or rises into a shot is already partway in at the cut
  (start it ~0.2-0.3 s before the shot): 0.4 s of an empty desk before the first edition slid in read as a mistake.

**Strobe limits.** The audit's flicker gate catches these, and they matter beyond looks (photosensitive viewers):
- A whole-frame light change (day to night, a lamp pulse) stays under ~1.5 cycles a second and never flashes more
  than 3 times a second. A 3.5 Hz day/night pulse for "years go by" failed the gate (Paper Town v2).
- A spinning hand or wheel turns less than one turn per ~10 frames, or it wagon-wheels.
- Flip-book pages (calendars, ledgers) get 8-10 frames of flight each and overlap; a page every 3 frames flickered
  at 6.9 % of the frame.

## 7. Rebuild, don't patch

When the owner rejects a look, rebuild the sets from the new assets. Do not keep the old pieces and add new ones
around them. Keeping the first cut's sets was what made the second cut "lazier" than the reference.

- Delete what you replace. A new printed bank sign in front of the old code-drawn one gave the film two signs.
- Lift every flat piece to its own height. Props lying on one sheet at the same height z-fight and flicker. Give
  each flat card its own lift (0.35 + i * 0.06 units worked) and never put two at the same depth.
- A card that lies flat and rises later is still readable from other cameras while it lies there. Hide it (or keep
  it out of shot) until it rises.

## 8. The check before you show it

Run all of this on the full render, every time, before the owner sees a frame:

1. Read the whole render log. Never pipe it through `grep` or `tail`: that hid a page error once.
2. `python scripts/film_audit.py out/film.mp4 --cuts <the SHOTS list>` and fix every shot it fails. Its void gate
   (30 % of the frame flat or empty) and flicker gate (0.4 % of the frame in patches flipping back and forth) passed
   the accepted cut and failed every rejected one.
3. Open every contact sheet it writes and look at the first, middle and last frame of every shot for what no gate
   catches:
   - [ ] an empty area or a dark wall with no lamp; a flat slab of one colour filling part of the frame;
   - [ ] the hero hidden or cut by a prop, a lamp post, scenery on the line of sight, or the frame edge; extras cut
         by the frame; dressing cut by the bottom edge of a tall frame;
   - [ ] a shot that opens empty before its subject slides in; smoke or puffs bigger than the subject wants;
   - [ ] sign letters on their board (a close still);
   - [ ] text cut by the frame, mirrored, or over a busy backdrop; a flat card readable before it rises;
   - [ ] a leftover from an earlier version, or anything doubled (two signs, two of the same prop side by side);
   - [ ] tile seams; speckle in a glow; a card edge-on; another set's backdrop showing;
   - [ ] the shot matches its plan row (section 4): FG, MID, BACK, CROWD, LIGHT and LIFE all visible.
4. Then the usual SKILL.md section 8 list.

Report what you checked and what you did not.

## 9. What the two rejected cuts looked like

So you recognise them in your own frames:

- **Cut 1.** Glossy cartoon cast with black outlines, 78 pieces in a wide, no glow, lasers as 3D tubes, a
  street-level camera, 30 fps. The skill was barely read.
- **Cut 2.** Fixed the cast, density, glow, wides, lasers and fps, but kept cut 1's sets. Plain box houses. A black
  void and an overexposed rectangle in a doorway. A flat blue slab filling the blueprint shot. A black void behind
  the lineup. An empty vault. Thick laser bars. Black voids behind the title and the end card. A plain envelope. A
  lamp post hiding a character. The owner called it lazier than the reference.
- **Cut 3 (accepted).** Everything in sections 2-7. The owner still found two signs, z-fighting props and a title
  cut by the frame. Section 8 is there so the next film ships without them.
