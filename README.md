# Procedural World Generator (Python)

## Run
    pip install pygame numpy
    python main.py          # random world
    python main.py 1234     # same seed, same world

## Controls
WASD/arrows move, E enters a cave (dark circle) or leaves from the yellow exit, M map, R new world.

## How it works
- Terrain: layered Perlin noise for height and moisture, which together choose the biome.
- Rivers: start in high ground and flow to the lowest neighbouring tile.
- Caves: cellular automata, keeping the largest connected area.
- Seed: all randomness comes from it, so worlds can be reproduced.
