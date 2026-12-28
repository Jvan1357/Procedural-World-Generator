# Procedural-World-Generator
A 2D exploration app written in Python that builds a new world from a single seed number. Layered Perlin noise shapes oceans, beaches, grasslands, forests, deserts and mountains, with rivers, villages and explorable caves.
Procedural World Generator

A 2D exploration app written in Python that builds a new world from a single seed number. Layered Perlin noise shapes oceans, beaches, grasslands, forests, deserts and mountains, with rivers, villages and explorable caves.

Features
Random 256 x 256 tile terrain surrounded by ocean
Biomes chosen from height and moisture maps
Rivers that flow downhill from high ground
Caves built with cellular automata
Villages placed across the grasslands
Reproducible worlds using seeds
Real-time exploration with a full map view
Requirements
Python 3
pygame
numpy
Installation and usage
pip install pygame numpy
python main.py          # random world
python main.py 1234     # world from seed 1234
Controls
Key	Action
WASD / arrows	Move
E	Enter a cave (dark circle) or leave from the yellow exit
M	Show or hide the map
R	Generate a new world
Project structure
world_generator/
├── main.py     # graphics, input and game loop
├── world.py    # terrain, river and cave generation
└── README.md
How it works
Noise: several layers of Perlin noise create a height map and a moisture map.
Biomes: each tile's type depends on its height and moisture.
Rivers: each starts on high ground and moves to the lowest unvisited neighbouring tile.
Caves: random walls are smoothed with cellular automata, keeping the largest connected area.
Seeds: all world randomness comes from the seed, so the same seed rebuilds the same world (with the same code and library versions).
Possible improvements
Roads between villages
Pixel art sprites
Saving and loading the player's position
Endless worlds generated in chunks
