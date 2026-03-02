from checkers.models import Point, SideType, CheckerType

# Сторона за которую играет игрок
PLAYER_SIDE = SideType.WHITE

# Размер поля
X_SIZE = Y_SIZE = 8
# Размер ячейки (в пикселях)
CELL_SIZE = 75

# Скорость анимации (больше = быстрее)
ANIMATION_SPEED = 7

# Количество ходов для предсказания
MAX_PREDICTION_DEPTH = 3

# Ширина рамки (Желательно должна быть чётной)
BORDER_WIDTH = 2 * 2

# Цвета игровой доски
FIELD_COLORS = ['#DCDCDC', '#000000']
# Цвет рамки при наведении на ячейку мышкой
HOVER_BORDER_COLOR = '#54b346'
# Цвет рамки при выделении ячейки
SELECT_BORDER_COLOR = '#944444'
# Цвет кружков возможных ходов
POSSIBLE_MOVE_CIRCLE_COLOR = '#944444'

# Возможные смещения ходов шашек
MOVE_OFFSETS = [
    Point(-1, -1),
    Point(1, -1),
    Point(-1, 1),
    Point(1, 1)
]

# Массивы типов белых и чёрных шашек [Обычная пешка, дамка]
WHITE_CHECKERS = [CheckerType.WHITE_REGULAR, CheckerType.WHITE_QUEEN]
BLACK_CHECKERS = [CheckerType.BLACK_REGULAR, CheckerType.BLACK_QUEEN]


def checkers_for_side(side: SideType):
    '''Возвращает (friendly_checkers, enemy_checkers) для указанной стороны'''
    if side == SideType.WHITE:
        return WHITE_CHECKERS, BLACK_CHECKERS
    elif side == SideType.BLACK:
        return BLACK_CHECKERS, WHITE_CHECKERS
    else:
        raise ValueError(f"Unknown side: {side}")
