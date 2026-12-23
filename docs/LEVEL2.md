# Level 2: Candy Kingdom (?level=2)
Read docs/CONTRACT.md first: look, ownership, budgets and rules all still apply. Level 1 is live and liked by players: **it must keep working and looking exactly as it does.** Level 2 runs as its own page load, so its assets load only there.
Core is done and tested with stand-ins: src/level/candy/layout.js, src/core/mission2.js. Run `node tools/shot.mjs tools/dev/candy.mjs --level 2` (SHOTS=1 for pictures) to walk the rules; add `--level 2` to any shot.mjs run.

## Stages (`G.mission.stage`)
0 cookie bank, cross the chocolate river. 1 lollipop forest: switch on 3 gumball machines in any order. 2 cake courtyard: splat 3 sliding targets to open the gingerbread castle gate. 3 castle arena: the giant Gloom. Colour zones: bank, forest, court, arena.

## New things in play
- `layout.pads` [{x,z,vy,r}]: jelly trampolines. `pad:bounce{pos,pad}`.
- `layout.river` {z0,z1,bridges:[[x0,x1]]}: sunken chocolate river, invisible walls (kind 'river', see:true: draw nothing for them). `layout.waterY`.
- `layout.machines` [{p,r}], `G.mission.mach` [bool]; `machine:on{n,pos}`.
- `G.mission.targets` [{pos (live Vector3), r, hits, need, done, flash 0..1, n}]; `target:hit{n,pos,done,k}`. `G.mission.open` + `gate:open{pos}`: the gate at z -20.6, x +-3.7, 4.4 high.
- `G.mission.sweets` [{n,p,got}]: 10 hidden golden sweets; `sweet:get{n,of,pos}`.
- `G.combat.rings` [{on,pos,r,max,speed}]: goo shockwaves on the floor, jump over them. `ring:start{pos,speed,max}`.
- `level:reset{}`: a new run began, put everything back.
- Boss `G.boss`: {pos, hp 1..0, phase 0..2, alive, spawn({pos,phase}), clear(), raycast(o,d,max) like enemies, damage(n,info), update(dt)}. Emits boss:wake{pos}, boss:phase{phase 1|2}, boss:call{n 1|2} (core sends small helpers), boss:windup{kind:'slam'|'volley'|'hop',dur,pos}, boss:slam{pos}, boss:hit{point,k}, boss:rescued{pos}. Uses `G.combat.ring()` and `G.combat.lob({origin,dir,source,damage,speed,r})`.

## layout kinds
wall biscuit fence | cookiehut cookie kiosk | gumdrop sugar gumdrop | macaron stack of macarons | wafer low wafer wall | donut half-sunk doughnut | chocbar wall of chocolate squares | cupcake giant cupcake | lolly lollipop tree (collision is the stick, the big head starts above 3.2 m) | cane candy cane post | machine giant gumball machine | bridgeRail | fountain chocolate fountain | deck raised wafer deck (2.6 m, player stands on top) | deckRail | castle, tower, backwall gingerbread castle.
