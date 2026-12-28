"""Run: python main.py [seed]"""
import random
import sys
import numpy as np
import pygame
import world as w

WIDTH, HEIGHT, TILE = 960, 640, 24
COLORS = np.array([
    (35, 90, 160), (70, 150, 215), (232, 210, 140), (125, 185, 70),
    (55, 135, 60), (220, 165, 60), (150, 140, 90), (120, 120, 125),
    (240, 245, 250), (80, 170, 230), (40, 30, 30), (190, 60, 60)])


class Game:
    def __init__(self, seed):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Procedural World Generator")
        self.font = pygame.font.SysFont(None, 24)
        self.new_world(seed)

    def new_world(self, seed):
        self.seed, self.tiles = seed, w.generate_world(seed)
        self.cave, self.show_map = None, False
        land = np.argwhere(self.tiles == w.GRASS)
        if len(land) == 0:
            land = np.argwhere(~np.isin(self.tiles, list(w.BLOCKED)))
        centre = np.abs(land - w.SIZE // 2).sum(axis=1).argmin()
        self.player = tuple(land[centre].tolist())
        # surface is indexed [x, y], the world is [row, column]
        self.minimap = pygame.surfarray.make_surface(COLORS[self.tiles].swapaxes(0, 1))

    def can_walk(self, y, x):
        if self.cave is not None:
            return (y, x) in self.cave
        return 0 <= y < w.SIZE and 0 <= x < w.SIZE and self.tiles[y, x] not in w.BLOCKED

    def use_cave(self):
        if self.cave is not None:
            if self.player == self.exit:
                self.cave, self.player = None, self.entrance
        elif self.tiles[self.player] == w.CAVE:
            self.entrance = self.player
            self.cave = w.generate_cave(self.seed, self.entrance)
            self.player = self.exit = min(self.cave)

    def draw_tile(self, y, x, rect):
        s = self.screen
        if self.cave is not None:
            s.fill((105, 90, 75) if (y, x) in self.cave else (35, 28, 25), rect)
            if (y, x) == self.exit:
                pygame.draw.circle(s, (250, 230, 120), rect.center, 9)
            return
        if not (0 <= y < w.SIZE and 0 <= x < w.SIZE):
            s.fill(COLORS[w.DEEP], rect)
            return
        t = self.tiles[y, x]
        base = w.GRASS if t in (w.VILLAGE, w.CAVE) else t
        s.fill(COLORS[base], rect)
        left, top, right, bottom = rect.left, rect.top, rect.right, rect.bottom
        if t == w.FOREST:
            pygame.draw.polygon(s, (25, 85, 40), [(rect.centerx, top + 2), (left + 4, bottom - 4), (right - 4, bottom - 4)])
        elif t in (w.MOUNTAIN, w.SNOW):
            pygame.draw.polygon(s, (85, 85, 95), [(rect.centerx, top + 3), (left + 1, bottom - 2), (right - 1, bottom - 2)])
        elif t == w.CAVE:
            pygame.draw.circle(s, COLORS[w.CAVE], rect.center, 9)
        elif t == w.VILLAGE:
            s.fill((235, 215, 180), (left + 5, top + 11, 14, 10))
            pygame.draw.polygon(s, COLORS[w.VILLAGE], [(rect.centerx, top + 2), (left + 2, top + 12), (right - 2, top + 12)])

    def draw(self):
        if self.show_map and self.cave is None:
            self.screen.fill((0, 0, 0))
            big = pygame.transform.scale(self.minimap, (HEIGHT, HEIGHT))
            left = (WIDTH - HEIGHT) // 2
            self.screen.blit(big, (left, 0))
            py, px = self.player
            pygame.draw.circle(self.screen, (255, 0, 255), (left + px * HEIGHT // w.SIZE, py * HEIGHT // w.SIZE), 6)
        else:
            py, px = self.player
            ox, oy = px * TILE - WIDTH // 2, py * TILE - HEIGHT // 2
            for y in range(oy // TILE, (oy + HEIGHT) // TILE + 1):
                for x in range(ox // TILE, (ox + WIDTH) // TILE + 1):
                    self.draw_tile(y, x, pygame.Rect(x * TILE - ox, y * TILE - oy, TILE, TILE))
            centre = (px * TILE - ox + TILE // 2, py * TILE - oy + TILE // 2)
            pygame.draw.circle(self.screen, (255, 255, 255), centre, 10)
            pygame.draw.circle(self.screen, (220, 40, 160), centre, 7)
        text = f"Seed {self.seed} | WASD/arrows: move | E: enter/exit cave | M: map | R: new world"
        label = self.font.render(text, True, (255, 255, 255), (0, 0, 0))
        self.screen.blit(label, (8, 8))
        pygame.display.flip()

    def run(self):
        clock, wait = pygame.time.Clock(), 0
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return pygame.quit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.new_world(random.randrange(1_000_000))
                    elif event.key == pygame.K_m:
                        self.show_map = not self.show_map
                    elif event.key == pygame.K_e:
                        self.use_cave()
            keys = pygame.key.get_pressed()
            dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            wait -= 1
            if (dx or dy) and wait <= 0 and not self.show_map:
                y, x = self.player
                if dx and self.can_walk(y, x + dx):
                    x += dx
                if dy and self.can_walk(y + dy, x):
                    y += dy
                self.player, wait = (y, x), 6
            self.draw()
            clock.tick(60)


if __name__ == "__main__":
    Game(int(sys.argv[1]) if len(sys.argv) > 1 else random.randrange(1_000_000)).run()
