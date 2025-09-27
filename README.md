<div align="center">

![logo](./docs/NoneBotPlugin.svg)

# nonebot_plugin_cs_price

</div>

## 📖 简介

基于[SteamDT开放平台](https://steamdt.com)以查询多平台的CS饰品价格

## 💿 安装

克隆本项目 将本项目的`nonebot_plugin_cs_price`文件夹放入nonebot设置的plugins目录下即可

## ⚙️ 配置

在 nonebot2 项目的`.env`文件中修改配置项

|      配置项     | 必填 |   默认值    |            说明            |
| :-------------: | :--: | :---------: | :------------------------: |
| CSDT_API_KEY    |  是  |      无     | SteamDT开放平台API Key     |
| CSDT_MAX_ITEMS  |  否  |      6      | 一次消息输出的最大饰品数量 |
 
> ![NOTE]    
> 你需要前往 [SteamDT开放平台](https://steamdt.com/my/setting?type=api) 获取API KEY
>

## 🎉 使用

|        指令(别名)        |   权限   |          参数          |                说明              |
| :----------------------: | :------: | :--------------------: | :------------------------------: |
|       查饰品(`cs`)       |   所有   | 以空格分隔的饰品关键词 |     查询指定饰品多平台的价格     |
|    查英文饰品(`encs`)    |   所有   | 以空格分隔的饰品关键词 |  以英文查询指定饰品多平台的价格  |
| 更新饰品数据(`updatecs`) | 超级用户 |           无           |         更新本地饰品数据         |


