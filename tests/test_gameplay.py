import os
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from main import (
    AudioManager,
    BLOCK_SIZE,
    HEIGHT,
    LEVELS,
    WORLD_WIDTH,
    Block,
    Goal,
    JumpDust,
    Object,
    Player,
    asset_path,
    build_level,
    handle_move,
)


class PlayerBehaviorTests(unittest.TestCase):
    def setUp(self):
        self.player = Player(100, 100, 50, 50)
        self.player.update_sprite()

    def test_head_collision_resets_fall_count_and_reverses_velocity(self):
        self.player.y_vel = -8
        self.player.fall_count = 12

        self.player.hit_head()

        self.assertEqual(self.player.fall_count, 0)
        self.assertEqual(self.player.y_vel, 8)

    def test_reset_restores_spawn_and_movement_state(self):
        self.player.rect.topleft = (400, 300)
        self.player.x_vel = 5
        self.player.y_vel = -8
        self.player.jump_count = 2
        self.player.fall_count = 10
        self.player.hit = True
        self.player.hit_count = 20
        self.player.invulnerability_frames = 10

        self.player.reset()

        self.assertEqual(self.player.rect.topleft, (100, 100))
        self.assertEqual(self.player.x_vel, 0)
        self.assertEqual(self.player.y_vel, 0)
        self.assertEqual(self.player.jump_count, 0)
        self.assertEqual(self.player.fall_count, 0)
        self.assertFalse(self.player.hit)
        self.assertEqual(self.player.hit_count, 0)
        self.assertEqual(self.player.invulnerability_frames, 0)

    def test_damage_uses_the_hit_sprite(self):
        self.player.make_hit()

        self.player.update_sprite()

        self.assertIs(self.player.sprite, self.player.SPRITES["hit_left"][0])

    def test_fire_contact_is_reported_but_nearby_fire_is_not(self):
        fire = Object(100, 100, 32, 32, "fire")
        fire.image.fill((255, 0, 0))
        fire.mask = pygame.mask.from_surface(fire.image)

        self.assertTrue(handle_move(self.player, [fire]))

        fire.rect.topleft = (300, 100)
        self.assertFalse(handle_move(self.player, [fire]))

    def test_goal_has_a_collision_mask(self):
        goal = Goal(100, 100)

        self.assertIsNotNone(pygame.sprite.collide_mask(self.player, goal))


class LevelLayoutTests(unittest.TestCase):
    def test_three_levels_build_with_distinct_layouts_and_goals(self):
        self.assertEqual(len(LEVELS), 3)
        self.assertEqual(len({level["name"] for level in LEVELS}), 3)
        self.assertEqual(len({level["background"] for level in LEVELS}), 3)

        for index, expected in enumerate(LEVELS):
            level, objects, goal, _, _ = build_level(index)
            self.assertIs(level, expected)
            self.assertEqual(goal.rect.x, WORLD_WIDTH - 180)
            self.assertEqual(
                sum(obj.name == "fire" for obj in objects),
                len(expected["fires"]),
            )

            floor_tiles = {
                obj.rect.x // BLOCK_SIZE
                for obj in objects
                if isinstance(obj, Block)
                and obj.rect.y == HEIGHT - BLOCK_SIZE
            }
            for gap_tile in expected["floor_gaps"]:
                self.assertNotIn(gap_tile, floor_tiles)

    def test_asset_loading_is_independent_of_current_directory(self):
        original_directory = os.getcwd()
        with tempfile.TemporaryDirectory() as other_directory:
            try:
                os.chdir(other_directory)
                self.assertTrue(
                    os.path.isfile(asset_path("Background", "Blue.png"))
                )
                level, _, _, _, _ = build_level(0)
                self.assertEqual(level["name"], "First Steps")
            finally:
                os.chdir(original_directory)


class PolishFeatureTests(unittest.TestCase):
    def test_audio_manager_creates_and_plays_effects_and_music(self):
        audio = AudioManager()

        self.assertEqual(
            set(audio.sounds),
            {"jump", "double_jump", "damage", "complete", "game_over"},
        )
        self.assertIsNotNone(audio.music)
        for sound_name in audio.sounds:
            audio.play(sound_name)
        audio.start_music()
        self.assertGreater(audio.music.get_num_channels(), 0)
        pygame.mixer.stop()

    def test_jump_dust_expires(self):
        effect = JumpDust(100, 100)

        for _ in range(effect.DURATION):
            effect.update()

        self.assertTrue(effect.finished)


if __name__ == "__main__":
    unittest.main()
