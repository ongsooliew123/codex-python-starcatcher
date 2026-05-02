import random
import unittest

from starcatcher import COMET, STAR, FallingObject, GameState, render


class StarcatcherTests(unittest.TestCase):
    def test_player_movement_is_clamped(self):
        state = GameState(width=5, height=5, player_col=0, rng=random.Random(1))
        state.tick("a")
        self.assertEqual(state.player_col, 0)

        state.player_col = 4
        state.tick("d")
        self.assertEqual(state.player_col, 4)

    def test_catching_star_increases_score(self):
        state = GameState(
            width=5,
            height=5,
            player_col=2,
            falling=[FallingObject(STAR, 3, 2)],
            rng=random.Random(2),
        )

        state.tick("s")

        self.assertEqual(state.score, 10)
        self.assertEqual(state.lives, 3)
        self.assertEqual(state.falling, [])

    def test_comet_hit_costs_life(self):
        state = GameState(
            width=5,
            height=5,
            player_col=2,
            falling=[FallingObject(COMET, 3, 2)],
            rng=random.Random(2),
        )

        state.tick("s")

        self.assertEqual(state.score, 0)
        self.assertEqual(state.lives, 2)
        self.assertEqual(state.falling, [])

    def test_last_life_loss_does_not_spawn_more_objects(self):
        state = GameState(
            width=5,
            height=5,
            lives=1,
            player_col=2,
            falling=[FallingObject(COMET, 3, 2)],
            rng=random.Random(1),
        )

        state.tick("s")

        self.assertTrue(state.is_over)
        self.assertEqual(state.lives, 0)
        self.assertEqual(state.falling, [])

    def test_unknown_command_does_not_advance_turn(self):
        state = GameState(width=5, height=5, rng=random.Random(3))

        state.tick("jump")

        self.assertEqual(state.turn, 0)
        self.assertFalse(state.is_over)
        self.assertIn("Unknown command", state.message)

    def test_quit_sets_game_over_without_advancing(self):
        state = GameState(width=5, height=5, rng=random.Random(4))

        state.tick("q")

        self.assertTrue(state.is_over)
        self.assertEqual(state.turn, 0)

    def test_seeded_spawn_is_deterministic(self):
        first = GameState(width=5, height=5, rng=random.Random(10))
        second = GameState(width=5, height=5, rng=random.Random(10))

        for command in ["s", "a", "d", "s", "s"]:
            first.tick(command)
            second.tick(command)

        self.assertEqual(first.score, second.score)
        self.assertEqual(first.lives, second.lives)
        self.assertEqual(first.player_col, second.player_col)
        self.assertEqual(first.falling, second.falling)

    def test_render_contains_hud_and_player(self):
        state = GameState(width=5, height=5, rng=random.Random(5))

        output = render(state)

        self.assertIn("Score: 0", output)
        self.assertIn("^", output)
        self.assertIn("Starcatcher", output)


if __name__ == "__main__":
    unittest.main()
