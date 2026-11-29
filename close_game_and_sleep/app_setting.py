"""关闭游戏并睡眠的设置声明。

框架按文件名约定（app_setting.py）在各插件目录里扫描这个文件，
自动在运行卡片上挂齿轮按钮。这里刻意不导入 Qt：
真正的界面类等到要显示时才 import，没界面的后端进程不会加载 PySide6。
"""

from one_dragon_qt.services.app_setting.app_setting_provider import (
    AppSettingProvider,
    SettingType,
)

from . import const


class CloseGameAndSleepAppSetting(AppSettingProvider):
    """关闭游戏并睡眠的设置声明。"""

    app_id: str = const.APP_ID
    setting_type: SettingType = SettingType.FLYOUT

    @staticmethod
    def get_setting_cls() -> type:
        # 惰性导入：界面依赖 Qt，放到真正要显示时才加载
        from .setting_flyout import CloseGameAndSleepSettingFlyout

        return CloseGameAndSleepSettingFlyout
