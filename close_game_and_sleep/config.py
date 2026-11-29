"""关闭游戏并睡眠 - 配置。

收尾动作三选一：关闭游戏并睡眠 / 关闭游戏并关机 / 自定义。
选「自定义」时再看下一项：仅关闭游戏、仅睡眠、仅关机。

配置文件位置：config/<实例>/<分组>/close_game_and_sleep.yml
读不到或读到不认识的旧值时一律回落到默认项，不让一个坏字段把整条一条龙拖垮。
"""

from enum import Enum

from one_dragon.base.config.config_item import ConfigItem
from one_dragon.base.operation.application.application_config import ApplicationConfig

from . import const


class AfterActionEnum(Enum):
    """「收尾动作」下拉框的选项：显示文本 → 配置值。"""

    CLOSE_AND_SLEEP = ConfigItem(
        '关闭游戏并睡眠', const.ACTION_CLOSE_AND_SLEEP,
        desc='先关闭绝区零，再让电脑进入睡眠（默认，和 1.0.0 的行为一样）',
    )
    CLOSE_AND_SHUTDOWN = ConfigItem(
        '关闭游戏并关机', const.ACTION_CLOSE_AND_SHUTDOWN,
        desc='先关闭绝区零，再关闭电脑。关机前留 60 秒，期间运行 shutdown /a 可以取消',
    )
    CUSTOM = ConfigItem(
        '自定义', const.ACTION_CUSTOM,
        desc='只做一件事，具体做哪件在下面「自定义动作」里选',
    )


class CustomActionEnum(Enum):
    """「自定义动作」下拉框的选项。"""

    CLOSE_GAME_ONLY = ConfigItem(
        '仅关闭游戏', const.CUSTOM_CLOSE_GAME,
        desc='只关闭游戏，电脑保持运行',
    )
    SLEEP_ONLY = ConfigItem(
        '仅睡眠', const.CUSTOM_SLEEP,
        desc='不关闭游戏，直接让电脑进入睡眠',
    )
    SHUTDOWN_ONLY = ConfigItem(
        '仅关机', const.CUSTOM_SHUTDOWN,
        desc='不关闭游戏，直接关闭电脑（此前同样留 60 秒可取消）',
    )


class CloseGameAndSleepConfig(ApplicationConfig):

    def __init__(self, instance_idx: int, group_id: str):
        ApplicationConfig.__init__(
            self,
            app_id=const.APP_ID,
            instance_idx=instance_idx,
            group_id=group_id,
        )

    @property
    def after_action(self) -> str:
        """收尾动作：关闭游戏并睡眠 / 关闭游戏并关机 / 自定义。"""
        value = self.get('after_action', const.ACTION_CLOSE_AND_SLEEP)
        if value not in const.AFTER_ACTION_VALUES:
            return const.ACTION_CLOSE_AND_SLEEP
        return value

    @after_action.setter
    def after_action(self, new_value: str) -> None:
        if new_value not in const.AFTER_ACTION_VALUES:
            new_value = const.ACTION_CLOSE_AND_SLEEP
        self.update('after_action', new_value)

    @property
    def custom_action(self) -> str:
        """自定义动作：仅关闭游戏 / 仅睡眠 / 仅关机（只在 after_action 为自定义时有意义）。"""
        value = self.get('custom_action', const.CUSTOM_CLOSE_GAME)
        if value not in const.CUSTOM_ACTION_VALUES:
            return const.CUSTOM_CLOSE_GAME
        return value

    @custom_action.setter
    def custom_action(self, new_value: str) -> None:
        if new_value not in const.CUSTOM_ACTION_VALUES:
            new_value = const.CUSTOM_CLOSE_GAME
        self.update('custom_action', new_value)

    @property
    def need_close_game(self) -> bool:
        """这一趟要不要先关闭游戏。

        关游戏并睡眠/关机：要；自定义里只有「仅关闭游戏」要，
        另外两个（仅睡眠、仅关机）游戏留着不动。
        """
        if self.after_action == const.ACTION_CUSTOM:
            return self.custom_action == const.CUSTOM_CLOSE_GAME
        return True

    @property
    def pc_action(self) -> str:
        """关游戏之后对电脑做什么：sleep / shutdown / none。"""
        action = self.after_action
        if action == const.ACTION_CLOSE_AND_SLEEP:
            return const.PC_ACTION_SLEEP
        if action == const.ACTION_CLOSE_AND_SHUTDOWN:
            return const.PC_ACTION_SHUTDOWN
        if self.custom_action == const.CUSTOM_SLEEP:
            return const.PC_ACTION_SLEEP
        if self.custom_action == const.CUSTOM_SHUTDOWN:
            return const.PC_ACTION_SHUTDOWN
        return const.PC_ACTION_NONE
