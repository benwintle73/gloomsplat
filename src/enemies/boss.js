// The giant Gloom of level 2. Its code and model are only fetched when a level has a boss. Interface: docs/LEVEL2.md
export async function createBoss(G) { return (await import('./boss/brain.js')).createBoss(G); }
