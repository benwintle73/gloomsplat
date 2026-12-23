# GLOOMSPLAT: Operation Colour Rescue. Shared contract
A first-person paint shooter for ages 6 to 14 that adults enjoy too. Three.js r187 (vendored: import 'three', 'three/addons/...'), plain ES modules, no bundler, static files. Runs on computers, iPads and phones, with mouse, PS/Xbox pad or touch. One level: **Toy Factory Takeover**, about 5 minutes.

This folder began as a COPY of a dark realistic shooter ("Saltwire", /home/user/saltwire). **Never write to /home/user/saltwire. Never open or copy its reference images.** Nothing realistic, military, dark, scary, bloody or gun-like may survive here: no soldiers, blood, brass shells, muzzle fire, real firearms, "kill/death" words on screen or in voice.

## The idea
Grey little creatures, the **Glooms**, have drained the colour from the toy factory. Splat one with paint and it bursts into a bright, happy creature (a **Glow**). Colour floods back into the world around it; clear an area and the whole zone blooms. You start in soft grey and finish in a riot of colour.
Player = Pip (small, brave, orange-and-white gloves). Guide on the radio = **Dot**, a cheerful little factory robot. Weapons: **Big Squeeze** (chunky full-auto paint blaster, 30 paintballs, reload = pop the paint canister out, shake it, slam it in) and **Bubble Cannon** (6 charges, wide burst of bubbles, reloads one bubble cell at a time). Running out of energy = "slimed", then you respawn.

## Look: premium stylised 3D, not cheap browser game
Think glossy vinyl toys and a modern animated film: big rounded forms with fat bevels, smooth subdivided surfaces, clean saturated colour blocking, soft sunlight with crisp-to-soft shadows, warm bounce, clearcoat highlights, rim light, gentle ambient occlusion, puffy clouds. Few materials, strong silhouettes, deliberate detail (screws like buttons, stitched seams, stickers, stars, googly bits). No noise textures, no grime, no thin fiddly parts, no plain default boxes, no flat untextured primitives.
Palette (sRGB): sky #6fd0ff to #dff6ff, sun warm #fff0cf, coral #ff5a4e, orange #ff9a2e, yellow #ffd23c, mint #3fd9a4, blue #2f8cff, violet #8a5cf6, pink #ff77b7, cream #fff5e2, navy ink #22305c (text and dark accents, never black).
GREY state: pale, soft, slightly lavender (#b9bccb mids), clearly lit and friendly-sad, never gloomy or dark. Shapes and paths must read just as well in grey.
Original designs only. Not Splatoon (no squids, ink-tank backpacks, tentacle hair), Nerf, LEGO studs, Minions, Monsters Inc, Toy Story, Among Us, Fall Guys, Mario, Pokemon. If a child would say "that's X", change it. No brand names or real logos.

## Colour system (core owns src/core/colour.js: read it)
`G.colour.tex`: R8 top-down mask, 128x224, half-metre cells, u=(x+32)/64, v=(z+56)/112. 0 grey, 1 colour. `G.colour.shown` 0..1 = whole-level progress (use it for sky and backdrop). Author every world asset in FULL colour; the render hook greys it by the mask, with a bright paint-like edge at the moving front. `material.userData.keepColour = true` opts out (creatures, player weapon, paint splats, fx, objective markers). Creatures handle their own grey and colour. `colour:flood{zone,pos}` fires when a zone blooms.

## Ownership (edit ONLY your files; for anything else message main with the exact patch)
- core (main): src/core/*, src/level/layout.js, index.html, style.css, tools/*.mjs, docs/CONTRACT.md
- render: src/render/*, assets/textures/render*, docs/RENDER.md, tools/dev/render/*
- level: src/level/* except layout.js, assets/models/level*, assets/textures/level*, tools/blender/level*, tools/dev/level/*
- creatures: src/enemies/*, assets/models/enemy*, tools/blender/enemy*, tools/dev/enemies/*
- weapons: src/weapons/* (gloves, blasters, ALL fx: splats, paintballs, goo balls, bubbles, confetti, puffs), assets/models/weapons*, tools/blender/weapons*, tools/dev/weapons/*
- audio: src/audio/*, assets/audio/*, tools/audio/*, tools/dev/audio/*
The old files in your folders are yours to rewrite, reuse or delete. Delete what you no longer use so the download stays small.

## Runtime (read src/core/*.js, they are short)
G = window.__G: renderer, scene, camera, viewScene, viewCamera (fov 54 at origin looking -Z; first-person blaster and hands, drawn after the world with cleared depth), physics, input, player, combat, mission, hud, colour, events, layout, time{t,dt}, settings, mobile (bool: phone or tablet), level, lighting, weapons, enemies, audio, assetBase. Boot: level, lighting, weapons, enemies, audio. step(dt): player, weapons, enemies, combat, mission, colour, level, audio, hud; then lighting.render(dt).
Exports that must keep working:
- `createLevel(G, progress)` -> {group, ground, update(dt), setCrane(t 0..1)}. Visuals must match layout.js boxes (collision) within 5 cm where players touch. Yaw etc. come from the boxes.
- `createLighting(G)` -> {render(dt), resize(w,h), warmup(progress), flash({pos,color,intensity,dur,view?}), stats(), setQuality(q)}. No shader compiles after warmup. G.settings.quality auto|low|medium|high|ultra with an automatic governor (quality.js already does this and is good).
- `createWeapons(G)` -> {update(dt), hud():{name,mag,reserve,magSize,spread,reloading,id}, refill(), rig, state}; sets player.ads, adsFov, noSprint; stats.shots/hits; calls player.addRecoil/punch.
- `createEnemies(G)` -> {list, spawn({pos,yaw,squad,mode:'patrol'|'guard'|'alert',path}), clear(), raycast(o,d,max)->{enemy,part:'head'|'torso'|'limb',point,normal,dist}|null, update(dt)}. enemy {alive,pos,squad,damage(n,{part,point,dir,force,source})->bool,alert(pos)}. `alive=false` the moment it is splatted; it may stay in the list for a while as a friend but must never block shots, paths or mission counts.
- `createAudio(G)` -> {update(dt), resume(), pause()}; event driven.
**Goo is a real, dodgeable projectile.** Creatures call `G.combat.fire({origin,dir,source:enemy,damage,speed?})`; combat flies the ball and handles hits. `G.combat.goo` = pooled [{on,pos,vel,r,t}], drawn by weapons fx.
Mesh materials: MeshStandardMaterial / MeshPhysicalMaterial so render can hook them.
## Events
weapon:fire{id,pos,mag} weapon:dry{id} weapon:reload{id,step:'start'|'magout'|'shake'|'magin'|'bolt'|'shell'|'pump'|'end'} weapon:switch{id} weapon:ads{on} | impact{point,normal,surface:'metal'|'concrete'|'wood',dir,source,power} (player paint hit the world) tracer{from,to,source} | goo:launch{enemy,pos} goo:splat{point,normal} bullet:whiz{point,dist} | enemy:hit{enemy,part,point,normal,dir,damage,killed} enemy:death{enemy,pos} (= rescued) enemy:fire{enemy,pos,dir} enemy:bark{enemy,type:'spot'|'flank'|'cover'|'reload'|'hurt'|'mandown'|'lost'} enemy:step{pos} | enemy:windup{enemy,pos,dur} enemy:bark also 'giggle' (warns of a throw from outside the view: never drop it) and 'taunt' | glow:land{enemy,pos,color} (~0.8 s after enemy:death) glow:hop{enemy,pos} glow:cheer{enemy,pos} glow:bye{enemy,pos,color} (pops away in the air); color = hex number | mission:win (6 s before mission:complete) | player:damage{amount,from,health} player:death (= slimed) player:step{surface,sprint,crouch,foot} player:land player:jump | mission:stage{stage} mission:objective mission:radio{who,text,dur} mission:crane{on} mission:checkpoint mission:respawn mission:complete | colour:flood{zone,pos} settings{key}
## Mission
0 front gate; 1 toy-box stacks (the old container lanes); 2 claw-machine plaza, reach the arcade booth; 3 hold the booth 60 s while the giant claw lowers the **Rainbow Engine** on to its cradle; 4 loading dock, reach the toy boat's gangway.
## layout.js kinds -> what they are now (collision stays; level models them)
container40/container20 = giant toy boxes and building blocks (rounded, big shapes and letters-free symbols: star, moon, duck, rocket, heart). openWall/openRoof = playground tunnel. wall/wallseg = toy-factory perimeter, crayon/pencil fence. guardbooth = ticket booth with striped awning. truck = giant toy delivery truck. barrier = foam bumper bar. crate = alphabet-free toy block. pallets = stack of picture books or puzzle pieces. drums = paint pots. forklift = wind-up toy digger. generator = giant wind-up music box. craneLeg/craneSill/gantry = giant claw machine frame, candy striped. hut* + console = arcade booth with joystick console. flatbed = cradle for the Rainbow Engine. spool = giant yo-yo/cotton reel. warehouse = toy assembly hall (conveyor, shelves of toys), rack = toy shelves. quayRail = xylophone or bead rail. bollard = chess-pawn-like peg. mast = pinwheel pole. winch = jack-in-the-box. ship = toy tugboat floating on a pastel ball-pit/paint-blue canal. Backdrop = toy-town towers, hills, balloons, clouds.
## Tools
- `node tools/shot.mjs script.mjs [--w 960 --h 540 --q high]` boots headless and runs `export default async ({page,ev,shot})`. In page: `__G.test.start(stage 0..4)`, `.step(sec)`, `.render(n)`, `.pose(x,y,z,yaw,pitch)`, `__G.input.keys.add('Mouse0'|'Mouse2'|'KeyW'...)`, `__G.colour.fill('gate'|'stacks'|'plaza'|'dock')`. yaw 0 looks toward -Z. Shots land in shots/. READ your screenshots and judge them hard, both grey and coloured.
- Blender 5.3 as a module: `/opt/bl/v/bin/python script.py` (bpy, numpy, scipy, pillow). Subsurf, fat bevels, weighted normals, Cycles AO bakes, armatures, GLB export (Y up). ffmpeg available. No network assets, everything is made here.
## Rules
- Budgets at high: < 250 draw calls, < 700k triangles for the WHOLE frame (level 350k visible, creatures 9k each, view model 60k). Assets total < 30 MB (level 12, weapons 4, creatures 4, audio 8). Phones must run it: textures 1024 max unless it really shows, few materials, atlases, merged geometry. No per-frame allocations in hot paths; pool everything.
- Readable plain modules, short comments, deterministic asset scripts.
- Do not git commit. 5 agents share this folder and 4 CPU cores: keep any one command under about a minute, never run a heavy job twice at once, stop only your own processes, use your own shot file names (prefix with your area).
- While other areas are half built the game may fail to boot because of someone else's file: tell main, and test with stubs meanwhile.
- Verify by running and LOOKING. Report honestly: what you saw, what is weak, own score out of 10. Final report under 250 words.
