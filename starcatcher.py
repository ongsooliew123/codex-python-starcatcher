"""Starcatcher: a small command-per-turn terminal game.

The game is intentionally implemented with only the Python standard library and
without curses, so it works in basic terminals and in automated tests.
"""

from __future__ import annotations

from dataclasses import dataclass
import argparse
import os
import random
import sys
from typing import Iterable


STAR = "star"
COMET = "comet"
COMMANDS = {
    "a": -1,
    "left": -1,
    "l": -1,
    "d": 1,
    "right": 1,
    "r": 1,
    "s": 0,
    "stay": 0,
    "": 0,
}


@dataclass(frozen=True)
class FallingObject:
    """One falling thing on the board."""

    kind: str
    row: int
    col: int

    @property
    def glyph(self) -> str:
        return "*" if self.kind == STAR else "!"


@dataclass
class GameState:
    width: int = 9
    height: int = 8
    lives: int = 3
    score: int = 0
    turn: int = 0
    player_col: int | None = None
    falling: list[FallingObject] | None = None
    rng: random.Random | None = None
    quit_requested: bool = False
    message: str = "Catch stars (*), dodge comets (!)."

    def __post_init__(self) -> None:
        if self.width < 5:
            raise ValueError("width must be at least 5")
        if self.height < 5:
            raise ValueError("height must be at least 5")
        if self.lives < 1:
            raise ValueError("lives must be positive")
        if self.player_col is None:
            self.player_col = self.width // 2
        if self.falling is None:
            self.falling = []
        if self.rng is None:
            self.rng = random.Random()

    @property
    def is_over(self) -> bool:
        return self.quit_requested or self.lives <= 0

    @property
    def level(self) -> int:
        return 1 + self.score // 50

    def tick(self, command: str) -> None:
        """Advance the game by one turn."""

        normalized = command.strip().lower()
        if normalized in {"q", "quit", "exit"}:
            self.quit_requested = True
            self.message = "You drifted back to the observatory."
            return

        if normalized not in COMMANDS:
            self.message = f"Unknown command {command!r}. Use a/d/s/q."
            return

        self.turn += 1
        self._move_player(COMMANDS[normalized])
        self._drop_objects()
        if self.lives <= 0:
            return
        self._spawn_object()

    def _move_player(self, delta: int) -> None:
        self.player_col = clamp(self.player_col + delta, 0, self.width - 1)

    def _drop_objects(self) -> None:
        next_falling: list[FallingObject] = []
        caught = 0
        hits = 0

        for obj in self.falling:
            dropped = FallingObject(obj.kind, obj.row + 1, obj.col)
            if dropped.row >= self.height - 1:
                if dropped.col == self.player_col:
                    if dropped.kind == STAR:
                        caught += 1
                    else:
                        hits += 1
                continue
            next_falling.append(dropped)

        if caught:
            self.score += 10 * caught
        if hits:
            self.lives = max(0, self.lives - hits)

        self.falling = next_falling
        if hits and caught:
            self.message = f"Caught {caught} star(s), but a comet clipped you."
        elif hits:
            self.message = "A comet hit your catcher!"
        elif caught:
            self.message = f"Caught {caught} falling star(s)."
        else:
            self.message = "The sky keeps moving."

    def _spawn_object(self) -> None:
        spawn_chance = min(0.45 + self.level * 0.04, 0.85)
        if self.rng.random() > spawn_chance:
            return

        kind = COMET if self.rng.random() < min(0.20 + self.level * 0.03, 0.45) else STAR
        col = self.rng.randrange(self.width)
        self.falling.append(FallingObject(kind, 0, col))


def clamp(value: int, lower: int, upper: int) -> int:
    return max(lower, min(value, upper))


def render(state: GameState) -> str:
    """Return a printable board for the current game state."""

    rows = [[" " for _ in range(state.width)] for _ in range(state.height)]
    for obj in state.falling:
        if 0 <= obj.row < state.height - 1 and 0 <= obj.col < state.width:
            rows[obj.row][obj.col] = obj.glyph

    rows[state.height - 1][state.player_col] = "^"
    border = "+" + "-" * state.width + "+"
    board_lines = [border]
    board_lines.extend("|" + "".join(row) + "|" for row in rows)
    board_lines.append(border)

    hud = (
        f"Score: {state.score}  Lives: {state.lives}  "
        f"Level: {state.level}  Turn: {state.turn}"
    )
    controls = "Move: a=left d=right s=stay q=quit"
    return "\n".join([hud, state.message, "Starcatcher", *board_lines, controls])


def clear_screen() -> None:
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def play(seed: int | None = None, input_stream: Iterable[str] | None = None) -> GameState:
    rng = random.Random(seed)
    state = GameState(rng=rng)
    scripted = iter(input_stream) if input_stream is not None else None

    while not state.is_over:
        clear_screen()
        print(render(state))
        if scripted is None:
            command = input("> ")
        else:
            try:
                command = next(scripted)
            except StopIteration:
                break
        state.tick(command)

    clear_screen()
    print(render(state))
    if state.lives <= 0:
        print(f"Game over. Final score: {state.score}")
    else:
        print(f"Final score: {state.score}")
    return state


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Play Starcatcher in your terminal.")
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Seed the random sky for reproducible games.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        play(seed=args.seed)
    except (EOFError, KeyboardInterrupt):
        print("\nThanks for playing Starcatcher.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
