import unittest
from pathlib import Path

import i18n
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtTest import QSignalSpy

import kr_toolkit.packages.icon_manager as icon_manager
from kr_toolkit.widgets.progress_dialog import ProgressDialog, StageItem


class ProgressDialogTest(unittest.TestCase):
    """`ProgressDialog` 进度对话框测试。"""

    stage_names = ["阶段一", "阶段二"]

    @classmethod
    def setUpClass(cls) -> None:
        """创建测试所需的 Qt 应用实例。"""
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def setUp(self) -> None:
        """创建进度对话框。"""
        self.dialog = ProgressDialog(stage_names=self.stage_names)

    def tearDown(self) -> None:
        """销毁进度对话框。"""
        self.dialog.close()
        self.dialog.deleteLater()

    def assert_stage_icon(
        self, stage: StageItem, expected_pixmap: QtGui.QPixmap
    ) -> None:
        """断言阶段项的图标与预期图标一致。"""
        self.assertEqual(
            stage.icon().pixmap(16, 16).toImage(), expected_pixmap.toImage()
        )

    def test_initial_state(self) -> None:
        """测试对话框的初始状态。"""
        self.assertEqual(self.dialog._stage_list_widget.count(), 2)
        self.assertEqual(self.dialog.get_stage(0).text(), "阶段一")
        self.assertEqual(self.dialog.get_stage(1).text(), "阶段二")
        self.assertEqual(self.dialog._stage_index, 0)
        self.assertEqual(self.dialog._item_progress, 0)

        for stage_index in range(2):
            stage: StageItem = self.dialog.get_stage(stage_index)
            self.assert_stage_icon(stage, icon_manager.get_hourglass_icon())
            self.assertTrue(stage._stage_progress_bar.isHidden())

    def test_close_button_hint_disabled(self) -> None:
        """测试窗口不显示关闭按钮。"""
        self.assertFalse(
            bool(self.dialog.windowFlags() & QtCore.Qt.WindowType.WindowCloseButtonHint)
        )

    def test_add_stage(self) -> None:
        """测试动态添加阶段。"""
        self.dialog.add_stage("阶段三")

        self.assertEqual(self.dialog._stage_list_widget.count(), 3)
        self.assertEqual(self.dialog.get_stage(2).text(), "阶段三")

    def test_start_and_item_process(self) -> None:
        """测试开始处理与项目进度累加。"""
        self.dialog.start(total_items=3)

        self.assertEqual(self.dialog._item_progress_bar.maximum(), 3)
        self.assertEqual(self.dialog._item_progress_bar.value(), 0)

        self.dialog.item_process_finish()
        self.assertEqual(self.dialog._item_progress_bar.value(), 1)

        self.dialog.item_process_finish()
        self.assertEqual(self.dialog._item_progress_bar.value(), 2)

    def test_item_process_start(self) -> None:
        """测试开始处理项目时显示路径并重置阶段。"""
        stage: StageItem = self.dialog.get_stage(0)
        self.dialog.stage_process_start(total_stage_progress=5)
        self.dialog.progress_stage()

        item_path = Path("foo/bar.png")
        self.dialog.item_process_start(item_path)

        self.assertEqual(self.dialog._item_path_label.text(), str(item_path))
        self.assert_stage_icon(stage, icon_manager.get_hourglass_icon())
        self.assertTrue(stage._stage_progress_bar.isHidden())
        self.assertEqual(stage._stage_progress_bar.value(), 0)

    def test_stage_process(self) -> None:
        """测试阶段进度开始、进展与完成。"""
        stage: StageItem = self.dialog.get_stage(0)

        self.dialog.stage_process_start(total_stage_progress=4)

        self.assert_stage_icon(stage, icon_manager.get_loader_icon())
        self.assertFalse(stage._stage_progress_bar.isHidden())
        self.assertEqual(stage._stage_progress_bar.maximum(), 4)
        self.assertEqual(stage._stage_progress_bar.value(), 0)

        for expected_value in range(1, 4):
            self.dialog.progress_stage()
            self.assertEqual(stage._stage_progress_bar.value(), expected_value)

        self.dialog.stage_process_finish()

        self.assert_stage_icon(stage, icon_manager.get_check_icon())
        self.assertEqual(self.dialog._stage_index, 1)
        self.assertIs(self.dialog.get_current_stage(), self.dialog.get_stage(1))

    def test_finish(self) -> None:
        """测试完成处理后切换按钮与提示文本。"""
        self.dialog.finish()

        self.assertEqual(
            self.dialog._info_text_label.text(),
            i18n.t("progress_dialog.FINISHED_TEXT"),
        )
        self.assertTrue(self.dialog._cancel_button.isHidden())
        self.assertFalse(self.dialog._close_button.isHidden())

    def test_cancel(self) -> None:
        """测试取消处理时禁用对话框并发出信号。"""
        spy = QSignalSpy(self.dialog.canceled)

        self.dialog.cancel()

        self.assertEqual(spy.count(), 1)
        self.assertFalse(self.dialog.isEnabled())
        self.assertEqual(
            self.dialog._info_text_label.text(),
            i18n.t("progress_dialog.INFO_CANCELING_TEXT"),
        )

    def test_escape_key_ignored(self) -> None:
        """测试按下 Esc 键时忽略事件。"""
        event = QtGui.QKeyEvent(
            QtCore.QEvent.Type.KeyPress,
            QtCore.Qt.Key.Key_Escape,
            QtCore.Qt.KeyboardModifier.NoModifier,
        )

        self.dialog.keyPressEvent(event)

        self.assertFalse(event.isAccepted())


if __name__ == "__main__":
    unittest.main()
