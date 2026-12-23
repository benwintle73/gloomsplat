# Render
Frame: creature shadow map, world (packed-float HDR, MSAA), optional AO multiply, first-person kit in the same target (depth cleared), quarter-res bloom, tone and grade. One sun, no three.js lights, no environment map, no baked files.

- `shader.js` material hook (on the prototype, so every MeshStandard/Physical material gets it, before or after boot). Sun + wrap, sky and warm bounce, analytic sky/room reflections (these drive clearcoat), map occlusion, room fill, rim, haze. **Colour return** lives here.
- `sun.js` cached world shadow map (level meshes with `castShadow`), live map around the player (everything outside the level group, plus parts moved by `setCrane` or flagged `mesh.userData.moves = true`), occlusion height field and room volumes built from `layout.js`, colour mask with freshness, flash lights.
- `sky.js` gradient, sun, clouds baked once to a panorama, rainbow that grows with `G.colour.shown`.
- `post.js` bloom, AO (high and ultra), Khronos-neutral style tone curve. `quality.js` tiers and governor: phones low to medium, tablets low to high, computers start on high.

## Moods
`MOODS` in `shader.js` holds each level's sun, sky, bounce, rim, cloud and haze values, keyed by `layout.id`. They are written into the shader source at boot, so they cost nothing per frame. Level 1's generated shaders must stay as they are.

## For other areas
- Anything in a level that moves, opens or disappears and has `castShadow` needs `mesh.userData.moves = true` before boot ends, or its shadow stays behind in the cached map (candy: targets and the castle gate).
- Author in full colour. `material.userData.keepColour = true` keeps a material out of the grey state (may be switched live) and gives it the stronger creature rim. Materials may set their own `onBeforeCompile`; ours runs after it.
- Grey keeps light and dark, so give neighbouring shapes different brightness, not only different hue.
- Clearcoat is cheap here and gives the vinyl look. Emissive is dimmed in grey areas. Values above about 1 start to bloom.
- Fresh paint: a surface reached by the mask is glossy and saturated for about a second, with a palette-coloured rim. Anything outside the map fades with `shown` instead.
- `G.lighting.flash({pos,color,intensity,dur})`: 3 pooled, unshadowed. Call `G.lighting.rebake()` if static level geometry changes after boot.

## Tools
`STUB=level,weapons,enemies,audio node tools/dev/render/bench.mjs <script>` runs with stand-ins for unfinished areas. Scripts: `tour.mjs` (grey, part, full), `front.mjs` (paint front in motion), `budget.mjs` (draws, triangles, late compiles).
Timings here come from a software renderer. Real frame rates must be checked on devices.
