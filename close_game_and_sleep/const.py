"""关闭游戏并睡眠 - 常量（插件身份与运行行为）。

APP_ID 是插件身份的唯一来源，目录名只用于定位。
PRIORITY 只影响「默认顺序」：现有应用最大是 3000，这里取 9999，
让本应用在一条龙默认列表里排到最后（新插件首次出现时仍然是未勾选状态）。
"""

APP_ID = 'close_game_and_sleep'
APP_NAME = '关闭游戏并睡眠'
DEFAULT_GROUP = True   # 进入一条龙应用列表
PRIORITY = 9999        # 默认排序放在最后
NEED_NOTIFY = False    # 收尾任务，不发通知
