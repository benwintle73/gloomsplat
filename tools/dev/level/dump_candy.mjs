// node tools/dev/level/dump_candy.mjs out.json : level 2 layout as json for candy_build.py
import fs from 'fs'; import { layout } from '../../../src/level/candy/layout.js'; fs.writeFileSync(process.argv[2], JSON.stringify(layout));
