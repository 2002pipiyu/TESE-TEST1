"""Terminal-based Snake game built with curses.

Run this module as a script to play. Use the arrow keys to move the snake,
press Space to pause/resume, and press Q to quit.
"""
from __future__ import annotations

import curses
import random
from dataclasses import dataclass
from enum import Enum
from typing import List, Tuple


Position = Tuple[int, int]


class Direction(Enum):
    UP = (-1, 0)
    DOWN = (1, 0)
    LEFT = (0, -1)
    RIGHT = (0, 1)

    @property
    def delta(self) -> Position:
        return self.value

    def is_opposite(self, other: "Direction") -> bool:
        return self.delta[0] + other.delta[0] == 0 and self.delta[1] + other.delta[1] == 0


@dataclass
class GameConfig:
    height: int = 20
    width: int = 40
    initial_speed_ms: int = 120
    speed_increase: int = 2


class SnakeGame:
    def __init__(self, window: "curses._CursesWindow", config: GameConfig | None = None) -> None:
        self.window = window
        self.config = config or GameConfig()
        self.direction = Direction.RIGHT
        middle_row = self.config.height // 2
        middle_col = self.config.width // 2
        self.snake: List[Position] = [
            (middle_row, middle_col + i) for i in range(2, -1, -1)
        ]
        self.food: Position = self._random_food_position()
        self.score = 0
        self.delay_ms = self.config.initial_speed_ms
        self.paused = False

    # Window helpers -----------------------------------------------------
    def setup_window(self) -> None:
        curses.curs_set(0)
        self.window.nodelay(True)
        self.window.keypad(True)
        self.window.clear()
        self.window.timeout(self.delay_ms)

    def draw_border(self) -> None:
        self.window.border()
        self.window.addstr(0, 2, f" Score: {self.score} ")
        pause_label = "Paused" if self.paused else "Running"
        self.window.addstr(0, self.config.width - 12, f" {pause_label} ")

    def draw_snake(self) -> None:
        for idx, (row, col) in enumerate(self.snake):
            char = "@" if idx == 0 else "#"
            self.window.addch(row + 1, col + 1, char)

    def draw_food(self) -> None:
        row, col = self.food
        self.window.addch(row + 1, col + 1, "*")

    # Game logic ---------------------------------------------------------
    def _random_food_position(self) -> Position:
        available_positions = [
            (row, col)
            for row in range(self.config.height)
            for col in range(self.config.width)
            if (row, col) not in self.snake
        ]
        return random.choice(available_positions)

    def update_direction(self, key: int) -> None:
        key_mapping = {
            curses.KEY_UP: Direction.UP,
            curses.KEY_DOWN: Direction.DOWN,
            curses.KEY_LEFT: Direction.LEFT,
            curses.KEY_RIGHT: Direction.RIGHT,
        }
        if key in key_mapping:
            new_direction = key_mapping[key]
            if not new_direction.is_opposite(self.direction):
                self.direction = new_direction

    def toggle_pause(self) -> None:
        self.paused = not self.paused
        self.window.timeout(0 if self.paused else self.delay_ms)

    def move_snake(self) -> bool:
        head_row, head_col = self.snake[0]
        delta_row, delta_col = self.direction.delta
        new_head = (head_row + delta_row, head_col + delta_col)

        # Wall collision
        if not (0 <= new_head[0] < self.config.height and 0 <= new_head[1] < self.config.width):
            return False

        # Self collision
        if new_head in self.snake:
            return False

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 1
            self.food = self._random_food_position()
            self.delay_ms = max(40, self.delay_ms - self.config.speed_increase)
            self.window.timeout(self.delay_ms)
        else:
            self.snake.pop()

        return True

    def draw(self) -> None:
        self.window.clear()
        self.draw_border()
        self.draw_food()
        self.draw_snake()
        self.window.refresh()

    def handle_input(self, key: int) -> bool:
        if key in (ord("q"), ord("Q")):
            return False
        if key == ord(" "):
            self.toggle_pause()
            return True
        if not self.paused:
            self.update_direction(key)
        return True

    def run(self) -> None:
        self.setup_window()

        while True:
            self.draw()
            key = self.window.getch()
            if key != -1 and not self.handle_input(key):
                break
            if self.paused:
                continue
            if not self.move_snake():
                break

        self._game_over()

    def _game_over(self) -> None:
        self.window.nodelay(False)
        self.window.clear()
        message = "Game Over!"
        score_msg = f"Final Score: {self.score}"
        instructions = "Press any key to exit."
        self.window.addstr(1, 2, message)
        self.window.addstr(2, 2, score_msg)
        self.window.addstr(4, 2, instructions)
        self.window.refresh()
        self.window.getch()


def main(stdscr: "curses._CursesWindow") -> None:
    game = SnakeGame(stdscr)
    game.run()


if __name__ == "__main__":
    curses.wrapper(main)
