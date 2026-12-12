# Fellowship Club sprite export: fc-sprite/1 sheets, kit v2 (chibi) + fc-creature/1 (pets & mounts)

v2 restyles everything chibi (head about 50% of body height, glossy eyes, pastel 4-shade ramps) but **keeps the player sheet contract byte-for-byte compatible**: same frame size, grid, row order, slot order and look-code v1. v1 files are kept in `v1/` for rollback.

## Player sheet PNG (unchanged contract)
- One RGBA PNG, frame **48x64**, grid **4 cols x 6 rows** (192x384).
- Rows: `0 walk_down`, `1 walk_up`, `2 walk_left`, `3 walk_right` (walk rows use cols 0-2; col 3 is empty),
  `4 idle` (cols = down, up, left, right), `5 action` (cols = down, up, left, right).
- Walk plays `seq [0,1,2,1]` at 8 fps (frame 1 is the neutral pose). Idle 2 fps, action 6 fps, no loop.
- Alpha is always 0 or 255, so nearest-neighbor scaling is safe. Feet sit on y=59 of each frame; anchor at (24, 60). Hip/seat point is (24, 47).
- PNGs from the page and from `render_look.py` are byte-identical (uncompressed deterministic encoder). Re-save through any optimizer if size matters.

## Player JSON (sent next to the PNG)
```json
{"format":"fc-sprite/1",
 "look":{"v":1,"body":"A|B","skin":"light|medium|tan|deep","hairc":"brown|black|auburn|blond|pink|lavender|silver",
         "wear":[["warrior_plate","bronze"],["sword_shield",null]]},
 "frame":{"w":48,"h":64},
 "sheet":{"w":192,"h":384,"cols":4,"rows":6,"rowsLayout":["walk_down","walk_up","walk_left","walk_right","idle","action"]},
 "anims":{"walk_down":{"row":0,"col":0,"frames":3,"fps":8,"loop":true,"seq":[0,1,2,1]}, "idle_left":{"row":4,"col":2,...}, "action_right":{"row":5,"col":3,...}},
 "slots":["body","underwear","clothes","armor","outer","hat","held","accessories"],
 "layers":[{"slot":"body","id":"body_male_medium","palette":"brown"}, {"slot":"hair","id":"hair_short","palette":"brown"}, ...]}
```
- Frame rect for an anim frame: `x = (anim.col + seq[i]) * 48`, `y = anim.row * 64`.
- New in v2: a `hair` entry in `layers`. Hair is its own layer (kit `hairStyles`), drawn at z **4.5**, after `outer` and before `hat`, so hoods, helms and hats sit over it. The 8 wear slots and their order are unchanged.

## The look object
`body` is `A` (male) or `B` (female), plus `skin`, `hairc`, and `wear` as `[pieceId, colorway]` pairs (colorway `null` = default colors).
Slot z-order: `body(0) > underwear(1) > clothes(2) > armor(3) > outer(4) > [hair 4.5] > hat(5) > held(6) > accessories(7)`.
v2 adds optional fields (any of them makes the look v2):
- `hair`: style id `short | spiky | ponytail | buns | long | bob`. Omitted = default (`short` for A, `ponytail` for B).
- `pet`: `{"sp":"starfox|wyrm|tortoise", "horns":..., "back":..., "tail":..., "mane":..., "feet":..., "saddle":..., "face":..., "pal":..., "acc":...}`
- `mount`: same shape, `sp` = `griffin|stag|boar`.
Creature fields other than `sp` are optional; a missing part uses the species default, `"none"` removes it. `pal` recolors the fur, `acc` recolors every part (`rose|mint|sky|butter|lilac|shadow|coral`).

## Look code (what "Send to Savage" shows)
- `FCL1.` + base64url(no padding) of the compact JSON look when the look has only v1 fields (so old decoders keep working).
- `FCL2.` + base64url of the same compact JSON with `"v":2` when it has `hair`, `pet` or `mount`.
- Both decode the same way (strip the 5-char prefix, base64url-decode, JSON). Every old FCL1 code still decodes and renders (in the v2 chibi art, default hair for its body).
- Hark renders with `python3 render_look.py <code> [out_prefix]`: writes `<prefix>.png/.json`, plus `<prefix>_pet.png/.json` and `<prefix>_mount.png/.json` when present, identical to the page's downloads.

## Pets & mounts sheet (fc-creature/1)
- Pets: frame **32x32**; mounts: frame **64x64**. Grid **4 cols x 4 rows** (128x128 or 256x256).
- Cols: `0 idle`, `1 walk_a`, `2 walk_b`, `3 action`. Rows: `0 down`, `1 up`, `2 left`, `3 right`.
- Anims: `idle_<dir>` col 0 (2 fps), `walk_<dir>` col 1, `seq [0,1]` (cols 1-2, 6 fps, loop), `action_<dir>` col 3 (6 fps, once).
- Feet on y = size-2; anchor at (size/2, size-1).
- Species: Starfox Cub (pounce + star sparkles), Pocket Wyrm (fire puff), Mossy Tortoise (shell spin), Sky Griffin (flap leap + wind), Crystal Stag (gallop + crystal trail), Warboar (charge + dust).
- Modular parts, composed in this order over the body: `tail > feet > mane > back > saddle > horns > face`.
  - horns: star_horns, wyrm_horns, fox_ears, griffin_crest, crystal_antlers, boar_tusks
  - back: feather_wings, dragon_wings, moss_shell, spiky_carapace
  - tail: fox_tails, wyrm_tail, griffin_plume, boar_tail, puff_tail
  - mane: fluffy_mane, bristle_mane
  - feet: paws, dragon_claws, hooves, armored_boots
  - saddle: bandana, leather_saddle, crystal_saddle, war_saddle
  - face (expressions): happy, starry, fierce, sleepy
  Every part is drawn for every species, so any part fits any creature.

```json
{"format":"fc-creature/1","kind":"mount","species":"griffin","look":{"sp":"griffin","pal":"sky"},
 "frame":{"w":64,"h":64},"sheet":{"w":256,"h":256,"cols":4,"rows":4,"colsLayout":["idle","walk_a","walk_b","action"],"rowsLayout":["down","up","left","right"]},
 "anims":{"idle_down":{"row":0,"col":0,...},"walk_down":{"row":0,"col":1,"frames":2,"seq":[0,1],...},"action_down":{"row":0,"col":3,...}},
 "layers":[{"part":"body","id":"griffin","palette":"sky"},{"part":"tail","id":"griffin_plume","palette":null},...],
 "rider":{"seat":{"down":[[32,34],[32,33],[32,34],[32,26]],"up":[...],"left":[...],"right":[...]},
          "riderFrameOffset":{"down":[[8,-13],[8,-14],[8,-13],[8,-21]],...},"riderHip":[24,47]}}
```

### Rider anchor (mounts only)
- `rider.seat[dir][col]` = saddle-top point inside the mount frame for that direction and frame (it moves with the walk bob and the action leap).
- `rider.riderFrameOffset[dir][col]` = `seat - riderHip` = where to put the **top-left of the 48x64 player frame**, relative to the mount frame's top-left. The player's hip (24,47) then lands on the saddle.
- Draw the mount frame first, then the player's frame for the same direction on top (the idle column of row 4 looks right while riding; the page's ride preview does exactly this). Use the mount's anchor for world position and collision.
- The same data is in `sprite-kit.json > creatures.species.<sp>.rider`.

## Monsters (v2)
- 4 frames in one row: `idle, move, attack, hurt`. Regular monsters 48x48; bosses (All-Seeing Pyramid, Melting Moon God) 64x64. `sprites.json` lists frame size, labels and suggested fps per monster.

## Adding a layer or part
Player layer: draw a 192x384 sheet on the grid and add it to `sprite-kit.json > layers` (`slot`, `name`, `z`, `file`, `palettes`).
`palettes[channel][name]` is an exact `{"#src":"#dst"}` color map, so recolors are lossless and outlines stay put.
Creature part: draw a 4x4 sheet for each species and add it under `creatures.species.<sp>.parts.<cat>.<id>` with `{file, palettes}`.
The page and render_look.py pick new entries up from the kit alone. Rebuild with `_src/build_v2.py` then `_src/build_generator.py`; parity test: `bash _src/parity/run.sh`.
