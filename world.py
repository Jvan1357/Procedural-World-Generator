"""World and cave generation (no graphics code here)."""
from collections import deque
import numpy as np

SIZE = 256
DEEP, WATER, SAND, GRASS, FOREST, DESERT, HILL, MOUNTAIN, SNOW, RIVER, CAVE, VILLAGE = range(12)
BLOCKED = {DEEP, WATER, SNOW}
NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def perlin(size, scale, rng):
    """2D Perlin noise, roughly in the range -1..1."""
    coords = np.arange(size) / scale
    x, y = np.meshgrid(coords, coords)
    xi, yi = x.astype(int), y.astype(int)
    xf, yf = x - xi, y - yi
    angles = rng.uniform(0, 2 * np.pi, (yi.max() + 2, xi.max() + 2))
    gx, gy = np.cos(angles), np.sin(angles)

    def dot(dx, dy):
        return gx[yi + dy, xi + dx] * (xf - dx) + gy[yi + dy, xi + dx] * (yf - dy)

    u, v = (t * t * t * (t * (t * 6 - 15) + 10) for t in (xf, yf))
    top = dot(0, 0) * (1 - u) + dot(1, 0) * u
    bottom = dot(0, 1) * (1 - u) + dot(1, 1) * u
    return (top * (1 - v) + bottom * v) * 1.41


def fractal(size, scale, rng, octaves=5):
    """Layer several noise octaves, then stretch to 0..1."""
    total = sum(perlin(size, scale / 2**i, rng) * 0.5**i for i in range(octaves))
    return (total - total.min()) / (total.max() - total.min())


def add_rivers(tiles, height, rng, count=30):
    sources = np.argwhere((height > 0.68) & (height < 0.85))
    if len(sources) == 0:
        return
    for y, x in rng.choice(sources, min(count, len(sources)), replace=False):
        pos, path = (int(y), int(x)), []
        seen = {pos}
        while tiles[pos] not in (DEEP, WATER, RIVER):
            path.append(pos)
            options = [(pos[0] + dy, pos[1] + dx) for dy, dx in NEIGHBOURS]
            options = [p for p in options
                       if 0 <= p[0] < SIZE and 0 <= p[1] < SIZE and p not in seen]
            if not options:
                break
            pos = min(options, key=lambda p: height[p])  # flow downhill
            seen.add(pos)
        for p in path:
            tiles[p] = RIVER


def scatter(tiles, allowed, kind, count, gap, rng):
    """Place features on allowed tiles, at least `gap` tiles apart."""
    spots = np.argwhere(np.isin(tiles, allowed))
    rng.shuffle(spots)
    placed = []
    for y, x in spots:
        if len(placed) == count:
            break
        if all(abs(y - a) + abs(x - b) >= gap for a, b in placed):
            tiles[y, x] = kind
            placed.append((y, x))


def generate_world(seed):
    rng = np.random.default_rng(seed)
    height = fractal(SIZE, 64, rng)
    moisture = fractal(SIZE, 48, rng)
    edge = np.linspace(-1, 1, SIZE)
    dist = np.maximum(*np.meshgrid(np.abs(edge), np.abs(edge)))
    height = height * (1 - dist**4)  # ocean around the map edges

    tiles = np.full((SIZE, SIZE), GRASS)
    tiles[moisture > 0.55] = FOREST
    tiles[moisture < 0.35] = DESERT
    tiles[height > 0.63] = HILL
    tiles[height > 0.72] = MOUNTAIN
    tiles[height > 0.84] = SNOW
    tiles[height < 0.38] = SAND
    tiles[height < 0.35] = WATER
    tiles[height < 0.27] = DEEP

    add_rivers(tiles, height, rng)
    scatter(tiles, [HILL, MOUNTAIN], CAVE, 25, 15, rng)
    scatter(tiles, [GRASS], VILLAGE, 20, 20, rng)
    return tiles


def reachable(floor, start):
    """All floor cells connected to start (flood fill)."""
    seen, queue = {start}, deque([start])
    while queue:
        y, x = queue.popleft()
        for dy, dx in NEIGHBOURS:
            p = (y + dy, x + dx)
            if p not in seen and floor[p]:
                seen.add(p)
                queue.append(p)
    return seen


def generate_cave(seed, pos, size=60):
    """Cellular-automata cave. The same seed and entrance give the same cave."""
    rng = np.random.default_rng([seed, *pos])
    while True:
        wall = rng.random((size, size)) < 0.45
        for _ in range(5):
            p = np.pad(wall, 1, constant_values=True).astype(int)
            around = sum(p[1 + dy:size + 1 + dy, 1 + dx:size + 1 + dx]
                         for dy in (-1, 0, 1) for dx in (-1, 0, 1))
            wall = around >= 5
        wall[[0, -1], :] = wall[:, [0, -1]] = True
        floor, left, best = ~wall, set(map(tuple, np.argwhere(~wall).tolist())), set()
        while left:  # keep only the largest connected region
            region = reachable(floor, next(iter(left)))
            left -= region
            best = max(best, region, key=len)
        if len(best) > size * size // 4:
            return best
