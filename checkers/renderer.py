from pathlib import Path
from time import sleep
from tkinter import Canvas

from PIL import Image, ImageTk

from checkers.models import Point, Move, CheckerType
from checkers.constants import CELL_SIZE, BORDER_WIDTH, FIELD_COLORS, HOVER_BORDER_COLOR, \
    SELECT_BORDER_COLOR, POSSIBLE_MOVE_CIRCLE_COLOR, ANIMATION_SPEED
from checkers.field import Field


class GameRenderer:
    def __init__(self, canvas: Canvas):
        self.__canvas = canvas
        self.__init_images()

    def __init_images(self):
        '''Инициализация изображений'''
        assets_dir = Path(__file__).parent.parent / 'assets'
        self.__images = {
            CheckerType.WHITE_REGULAR: ImageTk.PhotoImage(
                Image.open(assets_dir / 'white-regular.png').resize((CELL_SIZE, CELL_SIZE), Image.LANCZOS)),
            CheckerType.BLACK_REGULAR: ImageTk.PhotoImage(
                Image.open(assets_dir / 'black-regular.png').resize((CELL_SIZE, CELL_SIZE), Image.LANCZOS)),
            CheckerType.WHITE_QUEEN: ImageTk.PhotoImage(
                Image.open(assets_dir / 'white-queen.png').resize((CELL_SIZE, CELL_SIZE), Image.LANCZOS)),
            CheckerType.BLACK_QUEEN: ImageTk.PhotoImage(
                Image.open(assets_dir / 'black-queen.png').resize((CELL_SIZE, CELL_SIZE), Image.LANCZOS)),
        }

    def draw(self, field: Field, selected_cell: Point, hovered_cell: Point, animated_cell: Point,
             player_moves: list[Move]):
        '''Отрисовка сетки поля и шашек'''
        self.__canvas.delete('all')
        self._draw_field_grid(field, selected_cell, hovered_cell, player_moves)
        self._draw_checkers(field, animated_cell)

    def animate_move(self, field: Field, move: Move, animated_cell_callback):
        '''Анимация перемещения шашки'''
        animated_checker = self.__canvas.create_image(
            move.from_x * CELL_SIZE, move.from_y * CELL_SIZE,
            image=self.__images.get(field.type_at(move.from_x, move.from_y)),
            anchor='nw', tag='animated_checker'
        )

        # Вектора движения
        dx = 1 if move.from_x < move.to_x else -1
        dy = 1 if move.from_y < move.to_y else -1

        # Анимация
        for distance in range(abs(move.from_x - move.to_x)):
            for _ in range(100 // ANIMATION_SPEED):
                self.__canvas.move(animated_checker, ANIMATION_SPEED / 100 * CELL_SIZE * dx,
                                   ANIMATION_SPEED / 100 * CELL_SIZE * dy)
                self.__canvas.update()
                sleep(0.01)

    def _draw_field_grid(self, field: Field, selected_cell: Point, hovered_cell: Point,
                         player_moves: list[Move]):
        '''Отрисовка сетки поля'''
        for y in range(field.y_size):
            for x in range(field.x_size):
                self.__canvas.create_rectangle(
                    x * CELL_SIZE, y * CELL_SIZE,
                    x * CELL_SIZE + CELL_SIZE, y * CELL_SIZE + CELL_SIZE,
                    fill=FIELD_COLORS[(y + x) % 2], width=0, tag='boards'
                )

                # Отрисовка рамок у необходимых клеток
                if x == selected_cell.x and y == selected_cell.y:
                    self.__canvas.create_rectangle(
                        x * CELL_SIZE + BORDER_WIDTH // 2, y * CELL_SIZE + BORDER_WIDTH // 2,
                        x * CELL_SIZE + CELL_SIZE - BORDER_WIDTH // 2,
                        y * CELL_SIZE + CELL_SIZE - BORDER_WIDTH // 2,
                        outline=SELECT_BORDER_COLOR, width=BORDER_WIDTH, tag='border'
                    )
                elif x == hovered_cell.x and y == hovered_cell.y:
                    self.__canvas.create_rectangle(
                        x * CELL_SIZE + BORDER_WIDTH // 2, y * CELL_SIZE + BORDER_WIDTH // 2,
                        x * CELL_SIZE + CELL_SIZE - BORDER_WIDTH // 2,
                        y * CELL_SIZE + CELL_SIZE - BORDER_WIDTH // 2,
                        outline=HOVER_BORDER_COLOR, width=BORDER_WIDTH, tag='border'
                    )

                # Отрисовка возможных точек перемещения, если есть выбранная ячейка
                if selected_cell:
                    for move in player_moves:
                        if selected_cell.x == move.from_x and selected_cell.y == move.from_y:
                            self.__canvas.create_oval(
                                move.to_x * CELL_SIZE + CELL_SIZE / 3,
                                move.to_y * CELL_SIZE + CELL_SIZE / 3,
                                move.to_x * CELL_SIZE + (CELL_SIZE - CELL_SIZE / 3),
                                move.to_y * CELL_SIZE + (CELL_SIZE - CELL_SIZE / 3),
                                fill=POSSIBLE_MOVE_CIRCLE_COLOR, width=0, tag='possible_move_circle'
                            )

    def _draw_checkers(self, field: Field, animated_cell: Point):
        '''Отрисовка шашек'''
        for y in range(field.y_size):
            for x in range(field.x_size):
                # Не отрисовывать пустые ячейки и анимируемую шашку
                if field.type_at(x, y) != CheckerType.NONE and not (
                        x == animated_cell.x and y == animated_cell.y):
                    self.__canvas.create_image(
                        x * CELL_SIZE, y * CELL_SIZE,
                        image=self.__images.get(field.type_at(x, y)),
                        anchor='nw', tag='checkers'
                    )
