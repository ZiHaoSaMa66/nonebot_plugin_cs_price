from nonebot import on_command
from nonebot.adapters import Message
from nonebot.params import CommandArg
from nonebot.permission import SUPERUSER


from .utils import *
from .config import plugin_config

COMMAND_PREFIX = "?"
max_items = plugin_config.max_items

price = on_command(COMMAND_PREFIX+"查饰品", aliases={COMMAND_PREFIX+"cs"}, priority=5)

@price.handle()
async def _(args: Message = CommandArg()):
    user_input = args.extract_plain_text().strip()
    if not user_input:
        await price.finish("请输入要查询的饰品关键词，例如 ak 酒精 暗金")
    
    # 分割关键词并转换
    args_list = user_input.split()
    converted_keywords = convert_keywords(args_list)
    
    # await price.finish(f"debug >{converted_keywords}")
    
    print(f"debug >{converted_keywords =}")
    # print(f"debug >{converted_keywords =}")
    print(f"debug >{converted_keywords =}")
    # 模糊搜索匹配饰品
    matched_items = fuzzy_search(converted_keywords,"name")
    
    print(f"debug >{matched_items =}")
    # print(f"debug >{matched_items =}")
    print(f"debug >{matched_items =}")
    
    if not matched_items:
        await price.finish(f"没有找到匹配的饰品\n关键词: {' '.join(converted_keywords)}")
    
    
    # 限制最大查询数量

    if len(matched_items) > max_items:
        matched_items = matched_items[:max_items]
        await price.send(f"找到多个饰品，只展示前{max_items}个结果")
    
    # 获取价格数据
    market_names = [item["marketHashName"] for item in matched_items]
    price_response = await fetch_prices(market_names)
    
    if not price_response.get("success") or not price_response.get("data"):
        await price.finish("fetch_prices失败，请稍后再试")
    
    # 构建名称到 BatchPlatformPriceVO 的映射
    price_map = {
        item["marketHashName"]: item["dataList"]  # 注意取的是 dataList，直接传给 format
        for item in price_response["data"]
    }

    # 格式化并发送结果
    results = []
    for item in matched_items:
        market_hash_name = item["marketHashName"]
        data_list = price_map.get(market_hash_name, [])
        results.append(format_price_info(item, data_list))

    await price.finish("\n\n".join(results))

en_price = on_command(COMMAND_PREFIX+"查英文饰品",aliases={COMMAND_PREFIX+"encs"}, priority=5)

@en_price.handle()
async def _(args: Message = CommandArg()):
    user_input = args.extract_plain_text().strip()
    if not user_input:
        await price.finish("请输入要查询的饰品英文关键词，例如 ak 酒精 暗金")
    
    args_list = user_input.split()
    converted_keywords = convert_cn_2_eng(args_list)
    
    matched_items = fuzzy_search(converted_keywords,"marketHashName")
    
    if not matched_items:
        await price.finish(f"没有找到匹配的饰品\n关键词: {' '.join(converted_keywords)}")
    
    
    if len(matched_items) > max_items:
        matched_items = matched_items[:max_items]
        await price.send(f"找到多个饰品，只展示前{max_items}个结果")
    
    # 获取价格数据
    market_names = [item["marketHashName"] for item in matched_items]
    price_response = await fetch_prices(market_names)
    
    if not price_response.get("success") or not price_response.get("data"):
        await price.finish("fetch_prices失败，请稍后再试")
    
    
    # 构建名称到 BatchPlatformPriceVO 的映射
    price_map = {
        item["marketHashName"]: item["dataList"]  # 注意取的是 dataList，直接传给 format
        for item in price_response["data"]
    }

    # 格式化并发送结果
    results = []
    for item in matched_items:
        market_hash_name = item["marketHashName"]
        data_list = price_map.get(market_hash_name, [])
        results.append(format_price_info(item, data_list))

    await price.finish("\n\n".join(results))


update_db = on_command(COMMAND_PREFIX+"更新饰品数据", aliases={COMMAND_PREFIX+"updatecs"}, permission=SUPERUSER, priority=5)


@update_db.handle()
async def _():
    await update_db.send("正在更新饰品数据...")
    res = await fetch_base()
    await update_db.send(f"更新{'完成' if res else '失败'}")