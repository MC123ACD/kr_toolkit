import sys

from PySide6.QtWidgets import QApplication, QComboBox, QVBoxLayout, QWidget


class Demo(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)

        combo = QComboBox(self)
        combo.setEditable(True)  # 允许输入
        combo.addItems(["苹果", "香蕉", "橙子", "葡萄"])
        combo.setInsertPolicy(
            QComboBox.InsertPolicy.NoInsert
        )  # 输入的内容不自动加入列表
        combo.currentTextChanged.connect(lambda t: print("当前:", t))

        layout.addWidget(combo)


app = QApplication(sys.argv)
w = Demo()
w.show()
sys.exit(app.exec())
