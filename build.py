#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成电视端播放列表，只保留三组：
  央视频直播  —— CCTV 1~17（央视网官方 CDN，两条线路）
  央视与卫视  —— 全国省级卫视
  地方频道    —— 省市地面频道

每天由 GitHub Actions 自动跑一次并提交，订阅地址固定不变。
"""
import os
import re
import sys
from urllib.request import Request, urlopen

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

# 各地广电官方 CDN / 免签名地址（每天更新）
SRC_VB = os.environ.get(
    "SRC_VB", "https://raw.githubusercontent.com/vbskycn/iptv/master/tv/iptv4.m3u")
# 国际公开列表，用来补卫视缺口
SRC_ORG = os.environ.get(
    "SRC_ORG", "https://iptv-org.github.io/iptv/countries/cn.m3u")

CCTV_CN = {
    1: "综合", 2: "财经", 3: "综艺", 4: "中文国际", 5: "体育", 6: "电影",
    7: "国防军事", 8: "电视剧", 9: "纪录", 10: "科教", 11: "戏曲",
    12: "社会与法", 13: "新闻", 14: "少儿", 15: "音乐", 16: "奥林匹克",
    17: "农业农村",
}

# 央视网官方直播源，两套 CDN 互为备份
CCTV_CDN = [
    "https://cctvalih5ca.v.myalicdn.com/live/cctv{n}_2/index.m3u8",
    "https://cctvtxyh5ca.liveplay.myqcloud.com/live/cctv{n}_2/index.m3u8",
]

# iptv-org 英文台标 -> 中文卫视名
SAT_MAP = {
    "AnhuiTV.cn": "安徽卫视",
    "BeijingSatelliteTV.cn": "北京卫视",
    "BingtuanSatelliteTV.cn": "兵团卫视",
    "GuangdongSatelliteTV.cn": "广东卫视",
    "GuizhouTV.cn": "贵州卫视",
    "HebeiTV.cn": "河北卫视",
    "HeilongjiangTV.cn": "黑龙江卫视",
    "HunanTV.cn": "湖南卫视",
    "JiangsuSatelliteTV.cn": "江苏卫视",
    "JiangxiTV.cn": "江西卫视",
    "LiaoningTV.cn": "辽宁卫视",
    "NeiMonggolTV.cn": "内蒙古卫视",
    "NingxiaSatelliteChannel.cn": "宁夏卫视",
    "QinghaiTV.cn": "青海卫视",
    "ShandongSatelliteTV.cn": "山东卫视",
    "ShenzhenSatelliteTV.cn": "深圳卫视",
    "SichuanSatelliteTV.cn": "四川卫视",
    "TianjinTV.cn": "天津卫视",
    "YanbianSatelliteTV.cn": "延边卫视",
    "YunnanSatelliteTV.cn": "云南卫视",
    "ZhejiangSatelliteTV.cn": "浙江卫视",
}


def fetch(url):
    try:
        with urlopen(Request(url, headers={"User-Agent": UA}), timeout=60) as r:
            return r.read().decode("utf-8", "ignore")
    except Exception as e:
        print(f"[warn] 拉取失败 {url}: {e}", file=sys.stderr)
        return ""


def parse(text):
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("#EXTINF"):
            def g(k):
                m = re.search(k + r'="([^"]*)"', ln)
                return m.group(1) if m else ""
            name = ln.split(",", 1)[1].strip() if "," in ln else ""
            url, j = "", i + 1
            while j < len(lines):
                s = lines[j].strip()
                if s and not s.startswith("#"):
                    url = s
                    break
                if s.startswith("#EXTINF"):
                    break
                j += 1
            # 有些源把两条地址用 ; 拼在一行，只取第一条
            url = url.split(";")[0].strip()
            if url.startswith("http"):
                out.append(dict(name=name, url=url, group=g("group-title"), tid=g("tvg-id")))
            i = j
        else:
            i += 1
    return out


JUNK = re.compile(r"^(支持作者|更新时间|说明|公告)|^\d{4}-\d{2}-\d{2}|^\d+(\.\d+)?M$")


def main():
    print("[1] 拉取源")
    vb = [e for e in parse(fetch(SRC_VB)) if e["name"] and not JUNK.search(e["name"])]
    org = [e for e in parse(fetch(SRC_ORG)) if e["name"]]
    print(f"    vb={len(vb)}  org={len(org)}")
    if not vb and not org:
        print("[x] 两个源都拿不到，放弃本次更新", file=sys.stderr)
        sys.exit(1)

    # ---------- 央视频直播 ----------
    cctv = []
    for n, cn in sorted(CCTV_CN.items()):
        for idx, tpl in enumerate(CCTV_CDN):
            nm = f"CCTV-{n} {cn}" if idx == 0 else f"CCTV-{n} {cn} 备用"
            cctv.append((nm, tpl.format(n=n)))

    # ---------- 央视与卫视 ----------
    sat, seen = [], set()
    for e in vb:
        if e["group"] == "卫视频道":
            nm = re.sub(r"\s+", " ", e["name"]).strip()
            nm = re.sub(r"\s*(HEVC|50\s*FPS|高清|超清|IPV6)$", "", nm, flags=re.I).strip()
            if nm.endswith("卫视") and nm not in seen:
                seen.add(nm)
                sat.append((nm, e["url"]))

    for e in org:
        tid = re.sub(r"@.*", "", e["tid"])
        if tid in SAT_MAP:
            nm = SAT_MAP[tid]
            if nm not in seen:
                seen.add(nm)
                sat.append((nm, e["url"]))
    sat.sort(key=lambda t: t[0])

    # ---------- 地方频道 ----------
    local, lseen = [], set()
    for e in vb:
        if e["group"] == "地方频道":
            nm = re.sub(r"\s+", " ", e["name"]).strip()
            if nm and nm not in lseen:
                lseen.add(nm)
                local.append((nm, e["url"]))
    local.sort(key=lambda t: t[0])

    # ---------- 输出 ----------
    out = ["#EXTM3U", "", ]
    total = 0
    for gname, items in (("央视频直播", cctv), ("央视与卫视", sat), ("地方频道", local)):
        print(f"    {gname}: {len(items)}")
        total += len(items)
        for nm, url in items:
            out.append(f'#EXTINF:-1 group-title="{gname}",{nm}')
            out.append(url)
        out.append("")

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "playlist.m3u")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))
    print(f"[2] 写出 {path}，共 {total} 条")


if __name__ == "__main__":
    main()
