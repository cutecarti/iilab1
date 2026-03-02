from checkers.models import Move, SideType, CheckerType
from checkers.constants import MOVE_OFFSETS, checkers_for_side
from checkers.field import Field


class MoveGenerator:
    @staticmethod
    def get_moves_list(field: Field, side: SideType) -> list[Move]:
        '''Получение списка ходов'''
        moves_list = MoveGenerator.get_required_moves_list(field, side)
        if not moves_list:
            moves_list = MoveGenerator.get_optional_moves_list(field, side)
        return moves_list

    @staticmethod
    def get_required_moves_list(field: Field, side: SideType) -> list[Move]:
        '''Получение списка обязательных ходов'''
        moves_list = []

        try:
            friendly_checkers, enemy_checkers = checkers_for_side(side)
        except ValueError:
            return moves_list

        for y in range(field.y_size):
            for x in range(field.x_size):

                # Для обычной шашки
                if field.type_at(x, y) == friendly_checkers[0]:
                    for offset in MOVE_OFFSETS[:2] if side == SideType.WHITE else MOVE_OFFSETS[2:]:
                        if not field.is_within(x + offset.x, y + offset.y):
                            continue

                        if field.type_at(x + offset.x, y + offset.y) == CheckerType.NONE:
                            for offset1 in MOVE_OFFSETS:
                                if not field.is_within(x + offset.x + offset1.x, y + offset.y + offset1.y):
                                    continue

                                if field.type_at(x + offset.x + offset1.x, y + offset.y + offset1.y) in enemy_checkers:
                                    for offset2 in MOVE_OFFSETS:
                                        if not field.is_within(x + offset.x + offset1.x + offset2.x,
                                                               y + offset.y + offset1.y + offset2.y):
                                            continue
                                        if field.type_at(x + offset.x + offset1.x + offset2.x,
                                                         y + offset.y + offset1.y + offset2.y) in friendly_checkers:
                                            moves_list.append(Move(
                                                x, y,
                                                x + offset.x, y + offset.y,
                                                captured_at=[x + offset.x + offset1.x, y + offset.y + offset1.y]
                                            ))

                # Для дамки
                elif field.type_at(x, y) == friendly_checkers[1]:
                    for offset in MOVE_OFFSETS:
                        if not field.is_within(x + offset.x * 2, y + offset.y * 2):
                            continue

                        for shift in range(1, field.size):
                            if not field.is_within(x + offset.x * shift, y + offset.y * shift):
                                continue

                            if field.type_at(x + offset.x * shift, y + offset.y * shift) == CheckerType.NONE:
                                for offset1 in MOVE_OFFSETS:
                                    if not field.is_within(x + offset.x * shift + offset1.x,
                                                           y + offset.y * shift + offset1.y):
                                        continue

                                    if field.type_at(x + offset.x * shift + offset1.x,
                                                     y + offset.y * shift + offset1.y) in enemy_checkers:
                                        for offset2 in MOVE_OFFSETS:
                                            if not field.is_within(x + offset.x * shift + offset1.x + offset2.x,
                                                                   y + offset.y * shift + offset1.y + offset2.y):
                                                continue

                                            if field.type_at(x + offset.x * shift + offset1.x + offset2.x,
                                                             y + offset.y * shift + offset1.y + offset2.y) in friendly_checkers:
                                                moves_list.append(Move(
                                                    x, y,
                                                    x + offset.x * shift, y + offset.y * shift,
                                                    captured_at=[x + offset.x * shift + offset1.x,
                                                                 y + offset.y * shift + offset1.y]
                                                ))

                            elif field.type_at(x + offset.x * shift, y + offset.y * shift) in enemy_checkers:
                                if shift == 1:
                                    break
                                for offset1 in MOVE_OFFSETS:
                                    if not field.is_within(x + offset.x * shift + offset1.x,
                                                           y + offset.y * shift + offset1.y):
                                        continue

                                    if field.type_at(x + offset.x * shift + offset1.x,
                                                     y + offset.y * shift + offset1.y) in friendly_checkers:
                                        moves_list.append(Move(
                                            x, y,
                                            x + offset.x * (shift - 1), y + offset.y * (shift - 1),
                                            captured_at=[x + offset.x * shift, y + offset.y * shift]
                                        ))
                            else:
                                break

        return MoveGenerator._merge_captures(moves_list)

    @staticmethod
    def get_optional_moves_list(field: Field, side: SideType) -> list[Move]:
        '''Получение списка необязательных ходов'''
        moves_list = []

        try:
            friendly_checkers, _ = checkers_for_side(side)
        except ValueError:
            return moves_list

        for y in range(field.y_size):
            for x in range(field.x_size):
                # Для обычной шашки
                if field.type_at(x, y) == friendly_checkers[0]:
                    for offset in MOVE_OFFSETS[:2] if side == SideType.WHITE else MOVE_OFFSETS[2:]:
                        if not field.is_within(x + offset.x, y + offset.y):
                            continue

                        if field.type_at(x + offset.x, y + offset.y) == CheckerType.NONE:
                            moves_list.append(Move(x, y, x + offset.x, y + offset.y))

                # Для дамки
                elif field.type_at(x, y) == friendly_checkers[1]:
                    for offset in MOVE_OFFSETS:
                        if not field.is_within(x + offset.x, y + offset.y):
                            continue

                        for shift in range(1, field.size):
                            if not field.is_within(x + offset.x * shift, y + offset.y * shift):
                                continue

                            if field.type_at(x + offset.x * shift, y + offset.y * shift) == CheckerType.NONE:
                                moves_list.append(Move(x, y, x + offset.x * shift, y + offset.y * shift))
                            else:
                                break

        return moves_list

    @staticmethod
    def _merge_captures(moves_list: list[Move]) -> list[Move]:
        '''Объединяет ходы с одинаковыми (from, to) в один ход со списком всех захватов'''
        merged = {}
        order = []
        for move in moves_list:
            key = (move.from_x, move.from_y, move.to_x, move.to_y)
            if key not in merged:
                merged[key] = []
                order.append(key)
            if move.captured_at is not None and move.captured_at not in merged[key]:
                merged[key].append(move.captured_at)

        result = []
        for key in order:
            fx, fy, tx, ty = key
            captures = merged[key]
            result.append(Move(fx, fy, tx, ty, captured_at=captures if captures else None))
        return result
