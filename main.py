import array
import os
import random
import math
import sys
import pygame
from os import listdir
from os.path import isfile, join
pygame.init()

pygame.display.set_caption("Platformer")

WIDTH, HEIGHT = 1000, 800
FPS = 60
PLAYER_VEL = 5
BLOCK_SIZE = 96
WORLD_WIDTH = 1920
MAX_LIVES = 3

STATE_TITLE = "title"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_LEVEL_COMPLETE = "level_complete"
STATE_GAME_OVER = "game_over"
STATE_GAME_COMPLETE = "game_complete"

window = pygame.display.set_mode((WIDTH, HEIGHT))

TITLE_FONT = pygame.font.Font(None, 80)
HEADING_FONT = pygame.font.Font(None, 58)
BODY_FONT = pygame.font.Font(None, 36)
SMALL_FONT = pygame.font.Font(None, 28)


def asset_path(*parts):
    root = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, "assets", *parts)


LEVELS = [
    {
        "name": "First Steps",
        "background": "Blue.png",
        "world_width": WORLD_WIDTH,
        "platforms": [
            (0, HEIGHT - BLOCK_SIZE * 2),
            (BLOCK_SIZE * 3, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 8, HEIGHT - BLOCK_SIZE * 3),
        ],
        "fires": [BLOCK_SIZE * 5],
        "floor_gaps": [],
        "moving_saws": [],
    },
    {
        "name": "High Hops",
        "background": "Green.png",
        "world_width": WORLD_WIDTH,
        "platforms": [
            (0, HEIGHT - BLOCK_SIZE * 2),
            (BLOCK_SIZE * 3, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 6, HEIGHT - BLOCK_SIZE * 4),
            (BLOCK_SIZE * 9, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 12, HEIGHT - BLOCK_SIZE * 4),
            (BLOCK_SIZE * 15, HEIGHT - BLOCK_SIZE * 3),
        ],
        "fires": [BLOCK_SIZE * 5, BLOCK_SIZE * 10, BLOCK_SIZE * 15],
        "floor_gaps": [],
        "moving_saws": [],
    },
    {
        "name": "Fire Run",
        "background": "Purple.png",
        "world_width": WORLD_WIDTH,
        "platforms": [
            (0, HEIGHT - BLOCK_SIZE * 2),
            (BLOCK_SIZE * 3, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 6, HEIGHT - BLOCK_SIZE * 4),
            (BLOCK_SIZE * 8, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 11, HEIGHT - BLOCK_SIZE * 4),
            (BLOCK_SIZE * 14, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 16, HEIGHT - BLOCK_SIZE * 3),
        ],
        "fires": [
            BLOCK_SIZE * 4,
            BLOCK_SIZE * 9,
            BLOCK_SIZE * 15,
        ],
        "floor_gaps": [7, 12],
        "moving_saws": [],
    },
    {
        "name": "Skyline",
        "background": "Yellow.png",
        "world_width": 2880,
        "platforms": [
            (0, HEIGHT - BLOCK_SIZE * 2),
            (BLOCK_SIZE * 2, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 5, HEIGHT - BLOCK_SIZE * 4),
            (BLOCK_SIZE * 8, HEIGHT - BLOCK_SIZE * 5),
            (BLOCK_SIZE * 11, HEIGHT - BLOCK_SIZE * 4),
            (BLOCK_SIZE * 14, HEIGHT - BLOCK_SIZE * 5),
            (BLOCK_SIZE * 18, HEIGHT - BLOCK_SIZE * 4),
            (BLOCK_SIZE * 21, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 25, HEIGHT - BLOCK_SIZE * 4),
        ],
        "fires": [
            BLOCK_SIZE * 4,
            BLOCK_SIZE * 9,
            BLOCK_SIZE * 13,
            BLOCK_SIZE * 16,
            BLOCK_SIZE * 20,
            BLOCK_SIZE * 26,
        ],
        "floor_gaps": [6, 10, 16, 22],
        "moving_saws": [
            {"x": BLOCK_SIZE * 7, "y": HEIGHT - BLOCK_SIZE - 96,
             "min_x": BLOCK_SIZE * 7, "max_x": BLOCK_SIZE * 9,
             "speed": 2},
            {"x": BLOCK_SIZE * 24, "y": HEIGHT - BLOCK_SIZE - 160,
             "min_x": BLOCK_SIZE * 23, "max_x": BLOCK_SIZE * 26,
             "speed": 3},
        ],
    },
    {
        "name": "Gap Junction",
        "background": "Pink.png",
        "world_width": 2880,
        "platforms": [
            (0, HEIGHT - BLOCK_SIZE * 2),
            (BLOCK_SIZE * 3, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 6, HEIGHT - BLOCK_SIZE * 5),
            (BLOCK_SIZE * 9, HEIGHT - BLOCK_SIZE * 4),
            (BLOCK_SIZE * 12, HEIGHT - BLOCK_SIZE * 5),
            (BLOCK_SIZE * 16, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 19, HEIGHT - BLOCK_SIZE * 5),
            (BLOCK_SIZE * 22, HEIGHT - BLOCK_SIZE * 4),
            (BLOCK_SIZE * 25, HEIGHT - BLOCK_SIZE * 3),
        ],
        "fires": [
            BLOCK_SIZE * 2,
            BLOCK_SIZE * 5,
            BLOCK_SIZE * 8,
            BLOCK_SIZE * 11,
            BLOCK_SIZE * 14,
            BLOCK_SIZE * 17,
            BLOCK_SIZE * 21,
            BLOCK_SIZE * 27,
        ],
        "floor_gaps": [4, 7, 10, 13, 18, 23, 26],
        "moving_saws": [
            {"x": BLOCK_SIZE * 5, "y": HEIGHT - BLOCK_SIZE - 128,
             "min_x": BLOCK_SIZE * 4, "max_x": BLOCK_SIZE * 7,
             "speed": 3},
            {"x": BLOCK_SIZE * 14, "y": HEIGHT - BLOCK_SIZE - 192,
             "min_x": BLOCK_SIZE * 12, "max_x": BLOCK_SIZE * 16,
             "speed": 4},
            {"x": BLOCK_SIZE * 24, "y": HEIGHT - BLOCK_SIZE - 128,
             "min_x": BLOCK_SIZE * 22, "max_x": BLOCK_SIZE * 26,
             "speed": 4},
        ],
    },
    {
        "name": "Inferno Summit",
        "background": "Gray.png",
        "world_width": 2880,
        "platforms": [
            (0, HEIGHT - BLOCK_SIZE * 2),
            (BLOCK_SIZE * 2, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 4, HEIGHT - BLOCK_SIZE * 5),
            (BLOCK_SIZE * 7, HEIGHT - BLOCK_SIZE * 6),
            (BLOCK_SIZE * 10, HEIGHT - BLOCK_SIZE * 5),
            (BLOCK_SIZE * 13, HEIGHT - BLOCK_SIZE * 6),
            (BLOCK_SIZE * 16, HEIGHT - BLOCK_SIZE * 4),
            (BLOCK_SIZE * 19, HEIGHT - BLOCK_SIZE * 6),
            (BLOCK_SIZE * 22, HEIGHT - BLOCK_SIZE * 5),
            (BLOCK_SIZE * 25, HEIGHT - BLOCK_SIZE * 3),
            (BLOCK_SIZE * 28, HEIGHT - BLOCK_SIZE * 4),
        ],
        "fires": [
            BLOCK_SIZE * 3,
            BLOCK_SIZE * 6,
            BLOCK_SIZE * 8,
            BLOCK_SIZE * 11,
            BLOCK_SIZE * 15,
            BLOCK_SIZE * 18,
            BLOCK_SIZE * 21,
            BLOCK_SIZE * 24,
            BLOCK_SIZE * 27,
        ],
        "floor_gaps": [5, 9, 12, 17, 20, 23, 26],
        "moving_saws": [
            {"x": BLOCK_SIZE * 3, "y": HEIGHT - BLOCK_SIZE - 160,
             "min_x": BLOCK_SIZE * 2, "max_x": BLOCK_SIZE * 5,
             "speed": 4},
            {"x": BLOCK_SIZE * 9, "y": HEIGHT - BLOCK_SIZE - 224,
             "min_x": BLOCK_SIZE * 7, "max_x": BLOCK_SIZE * 11,
             "speed": 5},
            {"x": BLOCK_SIZE * 14, "y": HEIGHT - BLOCK_SIZE - 192,
             "min_x": BLOCK_SIZE * 12, "max_x": BLOCK_SIZE * 16,
             "speed": 5},
            {"x": BLOCK_SIZE * 21, "y": HEIGHT - BLOCK_SIZE - 224,
             "min_x": BLOCK_SIZE * 19, "max_x": BLOCK_SIZE * 23,
             "speed": 5},
        ],
    },
]

def flip(sprites):
    return [pygame.transform.flip(sprite, True, False) for sprite in sprites]


def load_sprite_sheets(dir1, dir2, width, height, direction=False):
    path = asset_path(dir1, dir2)
    images = [f for f in listdir(path) if isfile(join(path, f))]

    all_sprites = {}

    for image in images:
        sprite_sheet = pygame.image.load(join(path, image)).convert_alpha()

        sprites = []
        for i in range(sprite_sheet.get_width() // width):
            surface = pygame.Surface((width, height), pygame.SRCALPHA, 32)
            rect = pygame.Rect(i * width, 0, width, height)
            surface.blit(sprite_sheet, (0, 0), rect)
            sprites.append(pygame.transform.scale2x(surface))

        if direction:
            all_sprites[image.replace(".png", "") + "_right"] = sprites
            all_sprites[image.replace(".png", "") + "_left"] = flip(sprites)
        else:
            all_sprites[image.replace(".png", "")] = sprites

    return all_sprites


def get_block(size):
    path = asset_path("Terrain", "Terrain.png")
    image = pygame.image.load(path).convert_alpha()
    surface = pygame.Surface((size, size), pygame.SRCALPHA, 32)
    rect = pygame.Rect(96, 0, size, size)
    surface.blit(image, (0, 0), rect)
    return pygame.transform.scale2x(surface)


class Player(pygame.sprite.Sprite):
    COLOR = (255, 0, 0)
    GRAVITY = 1
    SPRITES = load_sprite_sheets("MainCharacters", "MaskDude", 32, 32, True)
    ANIMATION_DELAY = 3

    def __init__(self, x, y, width, height):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.spawn = (x, y)
        self.x_vel = 0
        self.y_vel = 0
        self.mask = None
        self.direction = "left"
        self.animation_count = 0
        self.fall_count = 0
        self.jump_count = 0
        self.hit = False
        self.hit_count = 0
        self.invulnerability_frames = 0

    def reset(self):
        self.rect.topleft = self.spawn
        self.x_vel = 0
        self.y_vel = 0
        self.direction = "left"
        self.animation_count = 0
        self.fall_count = 0
        self.jump_count = 0
        self.hit = False
        self.hit_count = 0
        self.invulnerability_frames = 0

    def jump(self):
        self.y_vel = -self.GRAVITY * 8
        self.animation_count = 0
        self.jump_count += 1
        if self.jump_count == 1:
            self.fall_count = 0

    def move(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy

    def make_hit(self):
        self.hit = True
        self.hit_count = 0

    def move_left(self, vel):
        self.x_vel = -vel
        if self.direction != "left":
            self.direction = "left"
            self.animation_count = 0

    def move_right(self, vel):
        self.x_vel = vel
        if self.direction != "right":
            self.direction = "right"
            self.animation_count = 0

    def loop(self, fps):
        self.y_vel += min(1, (self.fall_count / fps) * self.GRAVITY)
        self.move(self.x_vel, self.y_vel)

        if self.hit:
            self.hit_count += 1
            if self.hit_count > fps // 2:
                self.hit = False
                self.hit_count = 0
        if self.invulnerability_frames > 0:
            self.invulnerability_frames -= 1

        self.fall_count += 1
        self.update_sprite()

    def landed(self):
        self.fall_count = 0
        self.y_vel = 0
        self.jump_count = 0

    def hit_head(self):
        self.fall_count = 0
        self.y_vel *= -1

    def update_sprite(self):
        sprite_sheet = "idle"
        if self.hit:
            sprite_sheet = "hit"
        elif self.y_vel < 0:
            if self.jump_count == 1:
                sprite_sheet = "jump"
            elif self.jump_count == 2:
                sprite_sheet = "double_jump"
        elif self.y_vel > self.GRAVITY * 2:
            sprite_sheet = "fall"
        elif self.x_vel != 0:
            sprite_sheet = "run"

        sprite_sheet_name = sprite_sheet + "_" + self.direction
        sprites = self.SPRITES[sprite_sheet_name]
        sprite_index = (self.animation_count //
                        self.ANIMATION_DELAY) % len(sprites)
        self.sprite = sprites[sprite_index]
        self.animation_count += 1
        self.update()

    def update(self):
        self.rect = self.sprite.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.sprite)

    def draw(self, win, offset_x):
        if (self.invulnerability_frames > 0
                and self.invulnerability_frames % 8 < 4):
            return
        win.blit(self.sprite, (self.rect.x - offset_x, self.rect.y))


class Object(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, name=None):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.width = width
        self.height = height
        self.name = name

    def draw(self, win, offset_x):
        win.blit(self.image, (self.rect.x - offset_x, self.rect.y))


class Block(Object):
    def __init__(self, x, y, size):
        super().__init__(x, y, size, size)
        block = get_block(size)
        self.image.blit(block, (0, 0))
        self.mask = pygame.mask.from_surface(self.image)


class Fire(Object):
    ANIMATION_DELAY = 3

    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height, "fire")
        self.fire = load_sprite_sheets("Traps", "Fire", width, height)
        self.image = self.fire["off"][0]
        self.mask = pygame.mask.from_surface(self.image)
        self.animation_count = 0
        self.animation_name = "off"

    def on(self):
        self.animation_name = "on"

    def off(self):
        self.animation_name = "off"

    def loop(self):
        sprites = self.fire[self.animation_name]
        sprite_index = (self.animation_count //
                        self.ANIMATION_DELAY) % len(sprites)
        self.image = sprites[sprite_index]
        self.animation_count += 1

        self.rect = self.image.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.image)

        if self.animation_count // self.ANIMATION_DELAY > len(sprites):
            self.animation_count = 0


class MovingSaw(Object):
    def __init__(self, x, y, min_x, max_x, speed):
        super().__init__(x, y, 38, 38, "saw")
        sheet = pygame.image.load(asset_path("Traps", "Saw", "on.png")).convert_alpha()
        self.base_image = pygame.transform.scale(sheet, (38, 38))
        self.image = self.base_image
        self.mask = pygame.mask.from_surface(self.image)
        self.min_x = min_x
        self.max_x = max_x
        self.speed = speed
        self.direction = 1
        self.rotation = 0

    def loop(self):
        self.rect.x += self.speed * self.direction
        if self.rect.x <= self.min_x:
            self.rect.x = self.min_x
            self.direction = 1
        elif self.rect.x >= self.max_x:
            self.rect.x = self.max_x
            self.direction = -1

        self.rotation = (self.rotation + 12) % 360
        rotated = pygame.transform.rotate(self.base_image, self.rotation)
        self.image = rotated
        self.rect = rotated.get_rect(center=self.rect.center)
        self.mask = pygame.mask.from_surface(self.image)


class Goal(Object):
    def __init__(self, x, y):
        super().__init__(x, y, 48, 80, "goal")
        pygame.draw.rect(self.image, (230, 230, 230), (8, 0, 6, 80))
        pygame.draw.polygon(
            self.image, (65, 200, 105), [(14, 5), (47, 17), (14, 30)]
        )
        self.mask = pygame.mask.from_surface(self.image)


def make_tone_buffer(notes, note_duration, volume, sample_rate, channels):
    samples = array.array("h")
    frame_count = int(sample_rate * note_duration)
    fade_in_frames = max(1, int(sample_rate * 0.01))
    fade_out_frames = max(1, int(sample_rate * 0.03))

    for frequency in notes:
        for frame in range(frame_count):
            if frequency == 0:
                value = 0
            else:
                envelope = min(
                    1,
                    frame / fade_in_frames,
                    (frame_count - frame) / fade_out_frames,
                )
                phase = 2 * math.pi * frequency * frame / sample_rate
                value = int(32767 * volume * envelope * math.sin(phase))
            for _ in range(channels):
                samples.append(value)

    if sys.byteorder == "big":
        samples.byteswap()
    return samples.tobytes()


class AudioManager:
    def __init__(self):
        self.sounds = {}
        self.music = None

        try:
            mixer_settings = pygame.mixer.get_init()
            if mixer_settings is None:
                pygame.mixer.init(frequency=22050, size=-16, channels=1)
                mixer_settings = pygame.mixer.get_init()
                if mixer_settings is None:
                    raise pygame.error("The audio mixer did not initialize.")
            elif mixer_settings[1] != -16:
                pygame.mixer.quit()
                pygame.mixer.init(
                    frequency=mixer_settings[0], size=-16, channels=1
                )
                mixer_settings = pygame.mixer.get_init()
                if mixer_settings is None:
                    raise pygame.error("The audio mixer did not initialize.")

            sample_rate, _, channels = mixer_settings
            self.sounds = {
                "jump": pygame.mixer.Sound(buffer=make_tone_buffer(
                    (440, 660), 0.055, 0.22, sample_rate, channels
                )),
                "double_jump": pygame.mixer.Sound(buffer=make_tone_buffer(
                    (660, 880), 0.055, 0.22, sample_rate, channels
                )),
                "damage": pygame.mixer.Sound(buffer=make_tone_buffer(
                    (440, 330, 220), 0.07, 0.26, sample_rate, channels
                )),
                "complete": pygame.mixer.Sound(buffer=make_tone_buffer(
                    (523, 659, 784), 0.12, 0.2, sample_rate, channels
                )),
                "game_over": pygame.mixer.Sound(buffer=make_tone_buffer(
                    (330, 247, 196), 0.13, 0.2, sample_rate, channels
                )),
            }
            self.music = pygame.mixer.Sound(buffer=make_tone_buffer(
                (392, 0, 523, 0, 587, 0, 523, 0,
                 392, 0, 330, 0, 392, 0, 294, 0),
                0.16,
                0.1,
                sample_rate,
                channels,
            ))
            self.music.set_volume(0.18)
        except pygame.error as exc:
            print("Audio unavailable; continuing without sound: {}".format(exc))
            self.sounds = {}
            self.music = None

    def play(self, sound_name):
        sound = self.sounds.get(sound_name)
        if sound is not None:
            sound.play()

    def start_music(self):
        if self.music is not None and not self.music.get_num_channels():
            self.music.play(-1)


JUMP_DUST_IMAGE = pygame.image.load(
    asset_path("Other", "Dust Particle.png")
).convert_alpha()


class JumpDust:
    DURATION = 12

    def __init__(self, x, y):
        self.image = pygame.transform.scale(JUMP_DUST_IMAGE, (24, 24))
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.age = 0

    def update(self):
        self.age += 1
        self.rect.y -= 1

    def draw(self, window, offset_x):
        image = self.image.copy()
        image.set_alpha(255 * (self.DURATION - self.age) // self.DURATION)
        window.blit(image, (self.rect.x - offset_x, self.rect.y))

    @property
    def finished(self):
        return self.age >= self.DURATION


def build_level(level_index):
    level = LEVELS[level_index]
    gap_tiles = set(level["floor_gaps"])
    objects = [
        Block(tile * BLOCK_SIZE, HEIGHT - BLOCK_SIZE, BLOCK_SIZE)
        for tile in range(WORLD_WIDTH // BLOCK_SIZE)
        if tile not in gap_tiles
    ]
    objects.extend(
        Block(x, y, BLOCK_SIZE) for x, y in level["platforms"]
    )

    for x in level["fires"]:
        fire = Fire(x, HEIGHT - BLOCK_SIZE - 64, 16, 32)
        fire.on()
        objects.append(fire)

    for saw_data in level["moving_saws"]:
        objects.append(MovingSaw(
            saw_data["x"],
            saw_data["y"],
            saw_data["min_x"],
            saw_data["max_x"],
            saw_data["speed"],
        ))

    goal = Goal(level["world_width"] - 180, HEIGHT - BLOCK_SIZE - 80)
    background, bg_image = get_background(level["background"])
    return level, objects, goal, background, bg_image


def get_background(name):
    image = pygame.image.load(asset_path("Background", name))
    _, _, width, height = image.get_rect()
    tiles = []

    for i in range(WIDTH // width + 1):
        for j in range(HEIGHT // height + 1):
            pos = (i * width, j * height)
            tiles.append(pos)

    return tiles, image


def draw_centered_text(window, text, y, font, color=(255, 255, 255)):
    rendered = font.render(text, True, color)
    window.blit(rendered, rendered.get_rect(center=(WIDTH // 2, y)))


def draw_title(window, background, bg_image):
    for tile in background:
        window.blit(bg_image, tile)

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 110))
    window.blit(overlay, (0, 0))
    draw_centered_text(window, "MASK DUDE: FIRE RUN", 245, TITLE_FONT)
    draw_centered_text(window, "Press ENTER to start", 365, HEADING_FONT)
    draw_centered_text(window, "Arrows: move    Space: jump / double jump",
                       470, BODY_FONT)
    draw_centered_text(window, "P: pause    R: restart level    Esc: menu / quit",
                       515, BODY_FONT)
    pygame.display.update()


def draw(window, background, bg_image, player, objects, goal, offset_x,
         game_state, level, level_index, lives, effects, damage_flash_frames):
    for tile in background:
        window.blit(bg_image, tile)

    for obj in objects:
        obj.draw(window, offset_x)

    for effect in effects:
        effect.draw(window, offset_x)

    goal.draw(window, offset_x)
    player.draw(window, offset_x)

    if damage_flash_frames:
        flash = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        flash.fill((190, 20, 20, min(100, damage_flash_frames * 10)))
        window.blit(flash, (0, 0))

    hud = SMALL_FONT.render(
        "Level {}/{}: {}    Lives: {}".format(
            level_index + 1, len(LEVELS), level["name"], lives
        ),
        True,
        (255, 255, 255),
    )
    window.blit(hud, (20, 18))
    controls = SMALL_FONT.render(
        "Arrows: move   Space: jump   P: pause   R: restart",
        True,
        (255, 255, 255),
    )
    window.blit(controls, (20, 48))

    if game_state != STATE_PLAYING:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 165))
        window.blit(overlay, (0, 0))

        if game_state == STATE_PAUSED:
            title = "Paused"
            instructions = ("P or ENTER: resume", "R: restart level",
                            "ESC: return to title")
        elif game_state == STATE_LEVEL_COMPLETE:
            title = "Level complete!"
            instructions = ("ENTER: next level", "R: replay this level")
        elif game_state == STATE_GAME_OVER:
            title = "Game over"
            instructions = ("R: retry this level", "ENTER: return to title")
        else:
            title = "You completed all {} levels!".format(len(LEVELS))
            instructions = ("ENTER: return to title",)

        draw_centered_text(window, title, 330, HEADING_FONT)
        for line_index, instruction in enumerate(instructions):
            draw_centered_text(window, instruction, 405 + line_index * 42,
                               BODY_FONT)

    pygame.display.update()


def handle_vertical_collision(player, objects, dy):
    collided_objects = []
    for obj in objects:
        if obj.name == "saw":
            continue
        if pygame.sprite.collide_mask(player, obj):
            if dy > 0:
                player.rect.bottom = obj.rect.top
                player.landed()
            elif dy < 0:
                player.rect.top = obj.rect.bottom
                player.hit_head()

            collided_objects.append(obj)

    return collided_objects


def collide(player, objects, dx):
    player.move(dx, 0)
    player.update()
    collided_object = None
    for obj in objects:
        if obj.name == "saw":
            continue
        if pygame.sprite.collide_mask(player, obj):
            collided_object = obj
            break

    player.move(-dx, 0)
    player.update()
    return collided_object


def handle_move(player, objects):
    keys = pygame.key.get_pressed()

    hit_hazard = any(
        obj.name in ("fire", "saw") and pygame.sprite.collide_mask(player, obj)
        for obj in objects
    )

    player.x_vel = 0
    collide_left = collide(player, objects, -PLAYER_VEL * 2)
    collide_right = collide(player, objects, PLAYER_VEL * 2)

    if keys[pygame.K_LEFT] and not collide_left:
        player.move_left(PLAYER_VEL)
    if keys[pygame.K_RIGHT] and not collide_right:
        player.move_right(PLAYER_VEL)

    vertical_collide = handle_vertical_collision(player, objects, player.y_vel)
    return hit_hazard or any(
        obj.name == "fire" for obj in vertical_collide
    )


def main(window):
    clock = pygame.time.Clock()
    audio = AudioManager()
    audio.start_music()
    title_background, title_bg_image = get_background("Blue.png")
    game_state = STATE_TITLE
    level_index = 0
    level = None
    background = title_background
    bg_image = title_bg_image
    objects = []
    goal = None
    player = None
    lives = MAX_LIVES
    offset_x = 0
    scroll_area_width = 200
    effects = []
    damage_flash_frames = 0

    def load_level(index):
        nonlocal level, objects, goal, background, bg_image
        nonlocal player, lives, offset_x, level_index, effects
        nonlocal damage_flash_frames

        level_index = index
        level, objects, goal, background, bg_image = build_level(index)
        player = Player(100, 100, 50, 50)
        lives = MAX_LIVES
        offset_x = 0
        effects = []
        damage_flash_frames = 0

    run = True
    while run:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break

            if event.type == pygame.KEYDOWN:
                if game_state == STATE_TITLE:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        load_level(0)
                        game_state = STATE_PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        run = False
                        break
                elif game_state == STATE_PLAYING:
                    if event.key == pygame.K_ESCAPE:
                        game_state = STATE_TITLE
                    elif event.key == pygame.K_p:
                        game_state = STATE_PAUSED
                    elif event.key == pygame.K_r:
                        load_level(level_index)
                    elif (event.key == pygame.K_SPACE
                          and player.jump_count < 2):
                        is_double_jump = player.jump_count > 0
                        effects.append(
                            JumpDust(player.rect.centerx, player.rect.bottom)
                        )
                        player.jump()
                        audio.play(
                            "double_jump" if is_double_jump else "jump"
                        )
                elif game_state == STATE_PAUSED:
                    if event.key in (pygame.K_p, pygame.K_RETURN):
                        game_state = STATE_PLAYING
                    elif event.key == pygame.K_r:
                        load_level(level_index)
                        game_state = STATE_PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        game_state = STATE_TITLE
                elif game_state == STATE_LEVEL_COMPLETE:
                    if event.key == pygame.K_RETURN:
                        if level_index + 1 < len(LEVELS):
                            load_level(level_index + 1)
                            game_state = STATE_PLAYING
                        else:
                            game_state = STATE_GAME_COMPLETE
                    elif event.key == pygame.K_r:
                        load_level(level_index)
                        game_state = STATE_PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        game_state = STATE_TITLE
                elif game_state == STATE_GAME_OVER:
                    if event.key == pygame.K_r:
                        load_level(level_index)
                        game_state = STATE_PLAYING
                    elif event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                        game_state = STATE_TITLE
                elif game_state == STATE_GAME_COMPLETE:
                    if event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                        game_state = STATE_TITLE

        if not run:
            break

        if game_state == STATE_PLAYING:
            for effect in effects:
                effect.update()
            effects = [effect for effect in effects if not effect.finished]
            if damage_flash_frames > 0:
                damage_flash_frames -= 1

            for obj in objects:
                if isinstance(obj, Fire):
                    obj.loop()
                elif isinstance(obj, MovingSaw):
                    obj.loop()
            player.loop(FPS)
            hit_fire = handle_move(player, objects)
            fell = player.rect.top > HEIGHT
            died = fell or (
                hit_fire and player.invulnerability_frames == 0
            )

            if died:
                audio.play("damage")
                damage_flash_frames = 10
                lives -= 1
                if lives == 0:
                    audio.play("game_over")
                    game_state = STATE_GAME_OVER
                else:
                    player.reset()
                    player.make_hit()
                    player.invulnerability_frames = FPS // 2
                    player.update_sprite()
                    effects = []
                    offset_x = 0
            elif pygame.sprite.collide_mask(player, goal):
                audio.play("complete")
                game_state = STATE_LEVEL_COMPLETE

            if game_state == STATE_PLAYING and (
                    (player.rect.right - offset_x >= WIDTH - scroll_area_width
                     and player.x_vel > 0)
                    or (player.rect.left - offset_x <= scroll_area_width
                        and player.x_vel < 0)):
                offset_x += player.x_vel
                offset_x = max(
                    0, min(offset_x, level["world_width"] - WIDTH)
                )

        if game_state == STATE_TITLE:
            draw_title(window, title_background, title_bg_image)
        else:
            draw(window, background, bg_image, player, objects, goal, offset_x,
                 game_state, level, level_index, lives, effects,
                 damage_flash_frames)

    pygame.quit()


if __name__ == "__main__":
    main(window)
