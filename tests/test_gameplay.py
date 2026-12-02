import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from main import (
    BLOCK_SIZE,
    HEIGHT,
    LEVELS,
    WORLD_WIDTH,
    Block,
    Goal,
    Object,
    Player,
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

        self.player.reset()

        self.assertEqual(self.player.rect.topleft, (100, 100))
        self.assertEqual(self.player.x_vel, 0)
        self.assertEqual(self.player.y_vel, 0)
        self.assertEqual(self.player.jump_count, 0)
        self.assertEqual(self.player.fall_count, 0)
        self.assertFalse(self.player.hit)
        self.assertEqual(self.player.hit_count, 0)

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


if __name__ == "__main__":
    unittest.main()
