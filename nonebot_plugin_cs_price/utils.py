
from nonebot.log import logger
import httpx
import json

from .config import plugin_config

with open("dt.json","r",encoding="utf-8") as f:
    items_ = f.read()
    items = json.loads(items_)["data"]

async def fetch_base() -> bool:
    """获取 /open/cs2/v1/base 的基础信息喵～"""
    url_base = "https://open.steamdt.com/open/cs2/v1/base"
    res_json = await async_request("GET", url_base)
    if res_json:
        with open("dt.json", "w", encoding="utf-8") as f:
            f.write(json.dumps(res_json, ensure_ascii=False))
        print("done")
        return True
    return False

def convert_keywords(fitter_list: list[str]) -> list[str]:
    ray_word = {
        "略磨": "略有磨损",
        "崭新": "崭新出厂",
        "酒精": "久经沙场",
        "久经": "久经沙场",
        "破损": "破损不堪",
        "战痕": "战痕累累",
        "暗金": "StatTrak™",
        "ak": "AK-47",
        "野牛": "PP-野牛",
        "fms":"法玛斯",
        "pp":"PP-野牛",
        
        # ========== 武器别名 ==========
        "ak": "AK-47",
        "a4": "M4A4",
        "a1": "M4A1",
        "消音m4": "M4A1",
        "沙鹰": "沙漠之鹰",
        "大狙": "AWP",
        "鸟狙": "SSG 08",
        # "连狙": "G3SG1/SCAR-20",
        "吹风机": "MAC-10",
        "咖喱": "加利尔 AR",
        "553": "SG 553",
        "野牛": "PP-野牛",
        "pp": "PP-野牛",
        "fms": "法玛斯",
        "p90": "P90",
        "内格夫": "内格夫",
        # "新星": "新星泵霰弹枪",
        # "xm": "XM1014",
        "连喷": "XM1014",
        "截短": "截短霰弹枪",
        
        # ========== 特殊属性 ==========
        "计数器": "StatTrak™",
        # "全息": "全息贴纸",
        
        # ========== 刀型别名 ==========
        "刺": "刺刀",
        "蝴蝶": "蝴蝶刀",
        # "爪子": "爪刀",
        "折叠": "折叠刀",
        "锯齿": "锯齿爪刀",
        "骷髅": "骷髅匕首",
        "流浪": "流浪者匕首",
        "系绳": "系绳匕首",
        "肛塞":"暗影双匕",

        # ========== 皮肤黑话 ==========
        "龙狙": "巨龙传说",
        "永恒": "永恒之枪",
        "超导": "超导体",
        "渐变": "渐变之色",
        "伽马多普勒":"伽玛多普勒",
        "伽马":"伽玛",
        # "多普勒"

    }
    return [ray_word.get(word, word) for word in fitter_list]


def convert_cn_2_eng(fitter_list: list[str]) -> list[str]:
    ray = {
        "略磨": "Minimal Wear",
        "崭新": "Factory New",
        "酒精": "Field-Tested",
        "久经": "Field-Tested",
        "破损": "Well-Worn",
        "战痕": "Battle-Scarred",
        "暗金": "StatTrak™"
    }
    return [ray.get(word, word) for word in fitter_list]

def format_price_info(item: dict, data_list: list[dict]) -> str:
    """格式化饰品价格信息，展示多个平台数据喵~"""
    if not data_list:
        return f"饰品: {item['name']}\n❌ 没有获取到价格数据喵"
    
    # 平台名称映射（中文显示）
    platform_names = {
        "steam": "Steam",
        "buff": "Buff",
        "c5": "C5Game",
        "youpin": "悠悠有品",
    }
    
    # 平台展示优先级
    platform_order = ["steam","buff", "c5", "youpin"]
    
    # 收集所有平台数据
    platform_data = {
        entry["platform"].lower(): entry
        for entry in data_list
        if entry["platform"].lower() in platform_order
    }
    
    if not platform_data:
        return f"饰品: {item['name']}\n❌ 未找到有效平台数据"
    
    
    # 构建消息
    message = [f"【{item['name']}】"]
    
    for platform in platform_order:
        if platform in platform_data:
            data = platform_data[platform]
            # 格式化价格信息
            sell_price = data.get("sellPrice", 0)
            sell_count = data.get("sellCount", 0)
            bid_price = data.get("biddingPrice", 0)
            bid_count = data.get("biddingCount", 0)
            
            # 只展示有效价格数据
            if sell_price > 0 or bid_price > 0:
                platform_name = platform_names.get(platform, platform)
                message.append(f"> {platform_name} <")
                
                if sell_price > 0:
                    message.append(f"  在售: ¥{sell_price:.2f} (数量: {sell_count})")
                if bid_price > 0:
                    message.append(f"  求购: ¥{bid_price:.2f} (数量: {bid_count})")
    
    # 找出最低在售价和最高求购价
    all_sell_prices = [d["sellPrice"] for d in platform_data.values() if d.get("sellPrice", 0) > 0]
    all_bid_prices = [d["biddingPrice"] for d in platform_data.values() if d.get("biddingPrice", 0) > 0]

    if all_sell_prices:
        min_sell = min(all_sell_prices)
        message.append(f"\n🔥 全网最低在售价: ¥{min_sell:.2f}")
    if all_bid_prices:
        max_bid = max(all_bid_prices)
        message.append(f"💡 全网最高求购价: ¥{max_bid:.2f}")
    
    return "\n".join(message)

async def async_request(
    method: str,
    url: str,
    *,
    params: dict | None = None,
    json_data: dict | None = None,
    timeout: float = 10.0,
) -> dict:
    """通用的 httpx 请求封装喵～支持 GET / POST"""
    
    HEADERS = {
        "Authorization": f"Bearer {plugin_config.API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            if method.upper() == "POST":
                resp = await client.post(url, json=json_data, headers=HEADERS)
            elif method.upper() == "GET":
                resp = await client.get(url, params=params, headers=HEADERS)
            else:
                raise ValueError(f"不支持的请求方法: {method} 喵！")


            if not resp.json().get("success"):
                print("[请求失败] 请求成功，但返回数据不正确")
                return {}

            resp.raise_for_status()
            return resp.json()
    except Exception as e:
        print(f"[请求失败] {method} {url} 错误: {e}")
        return {}

async def fetch_prices(market_hash_names: list[str]) -> dict:
    """从API获取饰品价格数据喵～优先批量查询，如果失败就单个查询补救！"""
    if not market_hash_names:
        return {}

    url_batch = "https://open.steamdt.com/open/cs2/v1/price/batch"
    payload = {"marketHashNames": market_hash_names}

    res_json = await async_request("POST", url_batch, json_data=payload)
    if res_json.get("success") and res_json.get("data"):
        return res_json

    print(f"[fallback] 批量失败，尝试使用单个接口 fallback 喵～")

    # 如果批量失败，尝试逐个使用 single 查询 fallback 补齐喵
    url_single = "https://open.steamdt.com/open/cs2/v1/price/single"
    fallback_data = []
    for name in market_hash_names:
        single_res = await async_request("GET", url_single, params={"marketHashName": name})
        if single_res.get("success"):
            fallback_data.append({
                "marketHashName": name,
                "dataList": single_res.get("data", [])
            })
        else:
            print(f"单个查询失败: {name}, 错误信息: {single_res.get('errorMsg')}")

    return {
        "success": True,
        "data": fallback_data
    }

    
def fuzzy_search(fitter_list: list[str],search_key:str) -> list[dict]:

    """
    模糊搜索函数喵~会根据fitter_list里的关键字，匹配items中"name"字段的内容喵！ฅ^•ﻌ•^ฅ
    
    参数：
        fitter_list: 要匹配的关键词列表（会转换成小写后模糊匹配）
        search_key: 需要寻找的键 name 对应中文 marketHashName 对应英文
    
    返回：
        匹配成功的项目列表~喵
    """
    results = []

    # 把关键词都转成小写以方便匹配喵~
    fitter_list_lower = [word.lower() for word in fitter_list]

    for item in items:
        name = item.get(search_key, "").lower()  # 获取 name 字段并小写

        # 如果所有关键词都能在 name 中找到，才算匹配成功喵~
        if all(word in name for word in fitter_list_lower):
            results.append(item)

    return results