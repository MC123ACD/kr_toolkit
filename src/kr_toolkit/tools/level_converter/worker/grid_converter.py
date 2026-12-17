from ..dataclasses import GridData
from .converter import Converter


class GridConverter(Converter):
    """地形网格转换器。"""

    def run(self, plist_data: dict) -> GridData:
        columns: dict[int, list[tuple[int, int]]] = {}
        max_column = 0

        for cell in plist_data["grid_pc"]:
            column = int(cell["column"])
            row = int(cell["row"])
            terrain_type = int(cell["terrainType"])
            columns.setdefault(column, []).append((row, terrain_type))
            max_column = max(max_column, column)

        if not columns:
            return GridData()

        max_rows = max(len(cells) for cells in columns.values())
        grid = []
        for column in range(max_column + 1):
            if column not in columns:
                grid.append([1] * max_rows)
                continue

            cells = sorted(columns[column], key=lambda cell: cell[0], reverse=True)
            grid.append([257 if terrain == 2 else 1 for _, terrain in cells])

        return GridData(grid=grid)
