# tv-playlist

电视端直播订阅，只保留三组频道，**每天北京时间 03:00 自动更新**。

| 分组 | 内容 |
| --- | --- |
| 央视频直播 | CCTV-1 ~ CCTV-17，央视网官方 CDN，每台两条线路互为备份 |
| 央视与卫视 | 全国省级卫视约 29 套（北京 / 湖南 / 浙江 / 江苏 / 东方 / 广东 / 深圳 / 安徽 / 山东 / 天津 / 四川 / 辽宁 / 黑龙江 / 贵州 / 云南 / 陕西 / 山西 / 河北 / 江西 / 吉林 / 内蒙古 / 宁夏 / 青海 / 西藏 / 新疆 / 延边 / 兵团 / 东南 / 人间） |
| 地方频道 | 各地市 / 区县地面频道约 177 路（江苏、浙江、山东、四川、广东、福建等地覆盖较全） |

## 订阅地址

优先用第一个，打不开再换下一个（国内网络对 GitHub 直连时好时坏）：

```
https://raw.githubusercontent.com/molin778/tv-playlist/main/playlist.m3u
https://cdn.jsdelivr.net/gh/molin778/tv-playlist@main/playlist.m3u
https://ghproxy.net/https://raw.githubusercontent.com/molin778/tv-playlist/main/playlist.m3u
```

## 数据来源

- `vbskycn/iptv` —— 各省广电官方 CDN，地址不带签名，用来做卫视与地方频道的骨架
- `iptv-org/iptv` —— 公开频道索引，用来补卫视缺口
- 央视网官方直播 CDN（`cctvalih5ca.v.myalicdn.com` / `cctvtxyh5ca.liveplay.myqcloud.com`）

`build.py` 会把同名频道去重、按分组排序后写出 `playlist.m3u`，GitHub Actions 每天跑一次，
内容有变化才提交。

## 手动跑一次

```bash
python build.py
```

## 声明

本项目只做播放地址的收集与整理，不存储、不转播任何音视频内容。所有频道版权归各自权利人所有，
请仅在合法授权范围内使用。地址失效属于常态，欢迎提 issue 反馈。
