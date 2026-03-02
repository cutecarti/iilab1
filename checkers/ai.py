from math import inf
from random import choice

from checkers.models import Move, SideType, CheckerType
from checkers.constants import MAX_PREDICTION_DEPTH, WHITE_CHECKERS, BLACK_CHECKERS
from checkers.field import Field
from checkers.move_generator import MoveGenerator


class AIEngine:
    def __init__(self, field: Field):
        self.__field = Field.copy(field)

    def predict_optimal_moves(self, side: SideType) -> list[Move]:
        '''Предсказать лучший ход'''
        best_result = inf
        best_moves = []
        predicted_moves_list = self.__get_predicted_moves_list(side)

        if predicted_moves_list:
            field_copy = Field.copy(self.__field)
            for moves in predicted_moves_list:
                for move in moves:
                    self.__apply_move(move)

                try:
                    if side == SideType.WHITE:
                        result = self.__field.white_score / self.__field.black_score
                    elif side == SideType.BLACK:
                        result = self.__field.black_score / self.__field.white_score
                except ZeroDivisionError:
                    result = inf

                if result < best_result:
                    best_result = result
                    best_moves.clear()
                    best_moves.append(moves)
                elif result == best_result:
                    best_moves.append(moves)

                self.__field = Field.copy(field_copy)

        optimal_move = []
        if best_moves:
            for move in choice(best_moves):
                if side == SideType.WHITE and self.__field.type_at(move.from_x, move.from_y) in BLACK_CHECKERS:
                    break
                elif side == SideType.BLACK and self.__field.type_at(move.from_x, move.from_y) in WHITE_CHECKERS:
                    break

                optimal_move.append(move)

        return optimal_move

    def __get_predicted_moves_list(self, side: SideType, current_prediction_depth: int = 0,
                                   all_moves_list: list[Move] = None, current_moves_list: list[Move] = None,
                                   required_moves_list: list[Move] = None) -> list[Move]:
        '''Предсказать все возможные ходы'''
        if all_moves_list is None:
            all_moves_list = []
        if current_moves_list is None:
            current_moves_list = []
        if required_moves_list is None:
            required_moves_list = []

        if current_moves_list:
            all_moves_list.append(current_moves_list)
        else:
            all_moves_list.clear()

        if required_moves_list:
            moves_list = required_moves_list
        else:
            moves_list = MoveGenerator.get_moves_list(self.__field, side)

        if moves_list and current_prediction_depth < MAX_PREDICTION_DEPTH:
            field_copy = Field.copy(self.__field)
            for move in moves_list:
                self.__apply_move(move)

                self.__get_predicted_moves_list(
                    side.opposite(), current_prediction_depth + 1,
                    all_moves_list, current_moves_list + [move]
                )

                self.__field = Field.copy(field_copy)

        return all_moves_list

    def __apply_move(self, move: Move):
        '''Совершение хода без отрисовки (для AI-предсказаний)'''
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
