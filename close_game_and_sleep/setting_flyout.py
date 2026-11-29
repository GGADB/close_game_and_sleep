"""关闭游戏并睡眠的设置弹窗。

两个下拉框：
- 收尾动作：关闭游戏并睡眠 / 关闭游戏并关机 / 自定义
- 自定义动作：仅关闭游戏 / 仅睡眠 / 仅关机（只有上一项选「自定义」时才有意义，
  所以这时才显示出来，其它时候直接藏掉，免得让人以为它一直在生效）
"""

from __future__ import annotations

from PySide6.QtWidgets import QVBoxLayout

from one_dragon_qt.utils.config_utils import get_prop_adapter
from one_dragon_qt.widgets.app_setting.app_setting_flyout import AppSettingFlyout
from one_dragon_qt.widgets.setting_card.combo_box_setting_card import (
    ComboBoxSettingCard,
)

from . import const
from .config import AfterActionEnum, CloseGameAndSleepConfig, CustomActionEnum


class CloseGameAndSleepSettingFlyout(AppSettingFlyout):
    """关闭游戏并睡眠的设置弹窗。"""

    def _setup_ui(self, layout: QVBoxLayout) -> None:
        self.after_action_opt = ComboBoxSettingCard(
            icon='',
            title='收尾动作',
            content='一条龙跑到本任务时，关游戏之后让电脑做什么',
            options_enum=AfterActionEnum,
            margins=self.card_margins,
        )
        layout.addWidget(self.after_action_opt)

        self.custom_action_opt = ComboBoxSettingCard(
            icon='',
            title='自定义动作',
            content='上一项选「自定义」时执行这一个动作',
            options_enum=CustomActionEnum,
            margins=self.card_margins,
        )
        layout.addWidget(self.custom_action_opt)

        self.after_action_opt.value_changed.connect(self._on_after_action_changed)

    def init_config(self) -> None:
        config: CloseGameAndSleepConfig = self.ctx.run_context.get_config(
            app_id=const.APP_ID,
            instance_idx=self.ctx.current_instance_idx,
            group_id=self.group_id,
        )
        self.after_action_opt.init_with_adapter(
            get_prop_adapter(config, 'after_action'),
        )
        self.custom_action_opt.init_with_adapter(
            get_prop_adapter(config, 'custom_action'),
        )
        self._sync_custom_visible(config.after_action)

    def _on_after_action_changed(self, _index: int, value: object) -> None:
        """切换收尾动作时,顺手决定要不要露出「自定义动作」。"""
        self._sync_custom_visible(value)

    def _sync_custom_visible(self, value: object) -> None:
        self.custom_action_opt.setVisible(value == const.ACTION_CUSTOM)
