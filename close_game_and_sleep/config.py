from one_dragon.base.operation.application.application_config import ApplicationConfig

from . import const


class CloseGameAndSleepConfig(ApplicationConfig):
    """本应用没有可调项，保留配置类是为了满足 create_config 约定。

    配置文件位置：config/<实例>/<分组>/close_game_and_sleep.yml
    """

    def __init__(self, instance_idx: int, group_id: str):
        ApplicationConfig.__init__(
            self,
            app_id=const.APP_ID,
            instance_idx=instance_idx,
            group_id=group_id,
        )
