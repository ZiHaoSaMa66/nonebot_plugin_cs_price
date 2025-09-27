from nonebot import get_driver

class ConfigItemMissingError(Exception):
    """配置项缺失异常喵～"""
    pass

def get_config_item(key: str, default=None):
    """
    从 NoneBot2 的 .env 读取配置项目喵～
    
    :param key: 配置项名称，比如 "API_KEY"
    :param default: 默认值，如果不传就代表必填
    :return: 配置值
    :raises ConfigItemMissingError: 当配置项必填但未设置时抛出异常
    """
    driver = get_driver()
    config = driver.config

    value = getattr(config, key.lower(), None)

    if value is None:
        if default is None:  
            raise ConfigItemMissingError(f"必填配置项 `{key}` 未在 .env 中设置喵！")
        return default

    return value


class Config:
    def __init__(self):

        self.API_KEY = str(get_config_item("CSDT_API_KEY"))

        self.max_items = int(get_config_item("CSDT_MAX_ITEMS", 6))

plugin_config = Config()