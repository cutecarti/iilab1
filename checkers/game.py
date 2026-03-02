from tkinter import Canvas, Event, messagebox

from checkers.models import Point, Move, SideType, CheckerType
from checkers.constants import CELL_SIZE, PLAYER_SIDE, WHITE_CHECKERS, BLACK_CHECKERS, checkers_for_side
from checkers.field import Field
from checkers.move_generator import MoveGenerator
from checkers.ai import AIEngine
from checkers.renderer import GameRenderer


class Game:
    def __init__(self, canvas: Canvas, x_field_size: int, y_field_size: int):
        self.__canvas = canvas
        self.__field = Field(x_field_size, y_field_size)
        self.__renderer = GameRenderer(canvas)

        self.__player_turn = True

        self.__hovered_cell = Point()
        self.__selected_cell = Point()
        self.__animated_cell = Point()

        self.__draw()

        # Если игрок играет за чёрных, то совершить ход противника
        if PLAYER_SIDE == SideType.BLACK:
            self.__handle_enemy_turn()

    def __draw(self):
        '''Отрисовка'''
        player_moves = MoveGenerator.get_moves_list(self.__field, PLAYER_SIDE)
        self.__renderer.draw(self.__field, self.__selected_cell, self.__hovered_cell,
                             self.__animated_cell, player_moves)

    def mouse_move(self, event: Event):
        '''Событие перемещения мышки'''
        x, y = event.x // CELL_SIZE, event.y // CELL_SIZE
        if x != self.__hovered_cell.x or y != self.__hovered_cell.y:
            self.__hovered_cell = Point(x, y)

            # Если ход игрока, то перерисовать
            if self.__player_turn:
                self.__draw()

    def mouse_down(self, event: Event):
        '''Событие нажатия мышки'''
        if not self.__player_turn:
            return

        x, y = event.x // CELL_SIZE, event.y // CELL_SIZE

        # Если точка не внутри поля
        if not self.__field.is_within(x, y):
            return

        try:
            player_checkers, _ = checkers_for_side(PLAYER_SIDE)
        except ValueError:
            return

        # Если нажатие по шашке игрока, то выбрать её
        if self.__field.type_at(x, y) in player_checkers:
            self.__selected_cell = Point(x, y)
            self.__draw()
        elif self.__player_turn:
            move = Move(self.__selected_cell.x, self.__selected_cell.y, x, y)

            # Кэшируем список ходов
            moves_list = MoveGenerator.get_moves_list(self.__field, PLAYER_SIDE)

            # Если нажатие по ячейке, на которую можно походить
            if move in moves_list:
                move = moves_list[moves_list.index(move)]

                self.__handle_player_turn(move)

                # Если не ход игрока, то ход противника
                if not self.__player_turn:
                    self.__handle_enemy_turn()

    def __handle_move(self, move: Move):
        '''Совершение хода'''
        self.__animated_cell = Point(move.from_x, move.from_y)
        self.__draw()

        self.__renderer.animate_move(self.__field, move, None)
        self.__animated_cell = Point()

        # Изменение типа шашки, если она дошла до края
        if move.to_y == 0 and self.__field.type_at(move.from_x, move.from_y) == CheckerType.WHITE_REGULAR:
            self.__field.at(move.from_x, move.from_y).change_type(CheckerType.WHITE_QUEEN)
        elif move.to_y == self.__field.y_size - 1 and self.__field.type_at(move.from_x,
                                                                           move.from_y) == CheckerType.BLACK_REGULAR:
            self.__field.at(move.from_x, move.from_y).change_type(CheckerType.BLACK_QUEEN)

        # Изменение позиции шашки
        self.__field.at(move.to_x, move.to_y).change_type(self.__field.type_at(move.from_x, move.from_y))
        self.__field.at(move.from_x, move.from_y).change_type(CheckerType.NONE)

        # Удаление съеденных шашек
        if move.captured_at is not None:
            for cap in move.captured_at:
                self.__field.at(cap[0], cap[1]).change_type(CheckerType.NONE)

        self.__draw()

    def __handle_player_turn(self, move: Move):
        '''Обработка хода игрока'''
        self.__player_turn = False
        self.__handle_move(move)
        self.__selected_cell = Point()

    def __handle_enemy_turn(self):
        '''Обработка хода противника (компьютера)'''
        self.__player_turn = False

        engine = AIEngine(self.__field)
        optimal_moves_list = engine.predict_optimal_moves(PLAYER_SIDE.opposite())

        for move in optimal_moves_list:
            self.__handle_move(move)

        self.__player_turn = True

        self.__check_for_game_over()

    def __check_for_game_over(self):
        '''Проверка на конец игры'''
        game_over = False

        white_moves_list = MoveGenerator.get_moves_list(self.__field, SideType.WHITE)
        if not white_moves_list:
            # Белые выиграли
            messagebox.showinfo('Конец игры', 'Белые выиграли')
            game_over = True

        black_moves_list = MoveGenerator.get_moves_list(self.__field, SideType.BLACK)
        if not black_moves_list:
            # Чёрные выиграли
            messagebox.showinfo('Конец игры', 'Черные выиграли')
            game_over = True

        if game_over:
            # Новая игра
            self.__init__(self.__canvas, self.__field.x_size, self.__field.y_size)
