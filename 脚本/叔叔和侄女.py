# -*- coding: utf-8 -*-
import json
import re
from urllib.parse import quote, unquote, urljoin

import requests
from lxml import etree
from base.spider import Spider


class Spider(Spider):
    def getName(self): return "叔叔和侄女"

    def init(self, extend=""):
        self.host = "https://a1b2c3d4.shushu19.cc"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
            "Referer": self.host + "/"
        }
        self.img_headers = {"Referer": self.host + "/"}
        self.classes = [
            {"type_id": "1", "type_name": "国产传媒"},
            {"type_id": "2", "type_name": "国产剧情"},
            {"type_id": "58", "type_name": "网曝黑料"},
            {"type_id": "3", "type_name": "特色仓库"},
            {"type_id": "69", "type_name": "精品资源"},
            {"type_id": "78", "type_name": "热播片库"},
        ]
        self.filters = {c["type_id"]: [] for c in self.classes}

    def _get(self, url):
        try:
            response = requests.get(url, headers=self.headers, timeout=15, verify=False)
            response.raise_for_status()
            ct = response.headers.get("Content-Type", "")
            m = re.search(r"charset=([\w-]+)", ct)
            response.encoding = m.group(1) if m else "utf-8"
            return response.text
        except Exception:
            return ""

    def _fix(self, url):
        return urljoin(self.host + "/", url or "")

    def _parse_list(self, html):
        if not html:
            return []
        tree = etree.HTML(html)
        result, seen = [], set()
        for card in tree.xpath('//a[contains(@href,"/voddetail/")]'):
            match = re.search(r"/voddetail/(\d+)\.html", card.get("href", ""))
            if not match or match.group(1) in seen:
                continue
            vid = match.group(1)
            seen.add(vid)
            name = "".join(card.xpath('.//p[contains(@class,"vod-name")]//text()')).strip()
            if not name:
                name = "".join(card.xpath('.//text()')).strip()
            pic = ""
            for attr in ("@data-original", "@data-src", "@src"):
                vals = card.xpath(f'.//img[contains(@class,"vod-pic")]/{attr}')
                if vals:
                    pic = vals[0]
                    break
            pic = self._fix(pic) if pic and not pic.startswith("http") else pic
            if "/template/" in pic:
                pic = ""
            remark = "".join(card.xpath('.//span[contains(@class,"vod-date")]//text()')).strip()
            result.append({"vod_id": vid, "vod_name": name, "vod_pic": pic, "vod_remarks": remark})
        return result

    def _pagecount(self, tree, page):
        tail = tree.xpath('//a[contains(text(),"尾")]/@href')
        if tail:
            m = re.findall(r"-(\d+)\.html", tail[0])
            if m:
                return int(m[-1])
        values = [int(x) for x in tree.xpath('//a[contains(@href,"/vodtype/")]/@href') for x in re.findall(r"-(\d+)\.html", x)]
        return max(values + [page])

    def homeContent(self, filter):
        html = self._get(f"{self.host}/vodtype/1-1.html")
        return {
            "class": self.classes,
            "list": self._parse_list(html),
            "filters": self.filters,
            "header": self.img_headers
        }

    def homeVideoContent(self):
        return {"list": self._parse_list(self._get(f"{self.host}/vodtype/1-1.html"))}

    def categoryContent(self, tid, pg, filter, extend):
        page = max(1, int(pg or 1))
        url = f"{self.host}/vodtype/{tid}-{page}.html"
        html = self._get(url)
        tree = etree.HTML(html) if html else etree.HTML("<html/>")
        videos = self._parse_list(html)
        pc = self._pagecount(tree, page)
        return {
            "page": page,
            "pagecount": pc,
            "limit": len(videos),
            "total": pc * max(len(videos), 1),
            "list": videos,
            "header": self.img_headers
        }

    def detailContent(self, ids):
        result = []
        for vid in ids:
            html = self._get(f"{self.host}/voddetail/{vid}.html")
            if not html:
                continue
            tree = etree.HTML(html)
            name = "".join(tree.xpath('//div[contains(@class,"detail-pos")]//text()')).strip()
            if not name:
                name = "".join(tree.xpath('//h1//text() | //h2//text()')).strip()
            pic = ""
            for attr in ("@data-original", "@data-src", "@src"):
                vals = tree.xpath(f'//img[contains(@class,"detail-vod-pic")]/{attr}')
                if vals:
                    pic = vals[0]
                    break
            pic = self._fix(pic) if pic and not pic.startswith("http") else pic
            content = " ".join(x.strip() for x in tree.xpath('//span[contains(@class,"detail-intro")]//text() | //div[contains(@class,"detail-intro")]//text()') if x.strip())
            play_btns = tree.xpath('//a[contains(@href,"/vodplay/")]/@href')
            play_path = play_btns[0] if play_btns else ""
            if not play_path:
                continue
            result.append({
                "vod_id": str(vid),
                "vod_name": name,
                "vod_pic": pic,
                "vod_content": content,
                "vod_play_from": "蜗牛专线",
                "vod_play_url": f"正片${play_path}"
            })
        return {"list": result}

    def searchContent(self, key, quick, pg="1"):
        page = max(1, int(pg or 1))
        url = f"{self.host}/vodsearch/-------------.html?wd={quote(key)}&page={page}"
        html = self._get(url)
        tree = etree.HTML(html) if html else etree.HTML("<html/>")
        videos = self._parse_list(html)
        tail = tree.xpath('//a[contains(text(),"尾")]/@href')
        pagecount = 1
        if tail:
            m = re.findall(r"----------(\d+)---", tail[0])
            if m:
                pagecount = int(m[0])
        return {"page": page, "pagecount": pagecount, "list": videos}

    def playerContent(self, flag, id, vipFlags):
        url = self._fix(id)
        html = self._get(url)
        marker = "var player_aaaa="
        if marker in html:
            try:
                data = json.JSONDecoder().raw_decode(html.split(marker, 1)[1])[0]
                play_url = data.get("url", "")
                if int(data.get("encrypt", 0)) == 1:
                    play_url = unquote(play_url)
                if play_url and any(x in play_url.lower() for x in (".m3u8", ".mp4", ".flv")):
                    return {
                        "parse": 0,
                        "url": play_url,
                        "header": {"User-Agent": self.headers["User-Agent"], "Referer": url}
                    }
            except Exception:
                pass
        return {"parse": 1, "url": url, "header": self.headers}



# ---- TVBox 本地线路过滤（自动生成，勿改） ----
_TVBOX_DROP_LINES = []
_TVBOX_LINE_ORDER = ["蜗牛专线"]
_TVBOX_DROP_SUB = []
_TVBOX_ORDER_SUB = []
_TVBOX_SINK_SUB = []
_TVBOX_LINE_CAP = 4

def _tvbox_filter_lines(result, drop):
    if not isinstance(result, dict):
        return result
    items = result.get('list')
    if isinstance(items, list):
        for item in items:
            _tvbox_filter_item(item, drop)
    else:
        _tvbox_filter_item(result, drop)
    return result

def _tvbox_filter_item(item, drop):
    froms = item.get('vod_play_from') or ''
    urls = item.get('vod_play_url') or ''
    if not isinstance(froms, str) or not isinstance(urls, str):
        return
    if '$$$' not in froms:
        return
    parts_from = [f.strip() for f in froms.split('$$$')]
    parts_url = urls.split('$$$')
    if len(parts_from) != len(parts_url):
        return
    keep = [(f, u) for f, u in zip(parts_from, parts_url) if f not in drop and not any(s in f for s in _TVBOX_DROP_SUB)]
    if not keep or len(keep) == len(parts_from):
        return
    item['vod_play_from'] = '$$$'.join(f for f, _ in keep)
    item['vod_play_url'] = '$$$'.join(u for _, u in keep)

def _tvbox_sort_lines(result, order):
    if not order and not _TVBOX_ORDER_SUB:
        return result
    if not isinstance(result, dict):
        return result
    items = result.get('list')
    if isinstance(items, list):
        for item in items:
            _tvbox_sort_item(item, order)
    else:
        _tvbox_sort_item(result, order)
    return result

def _tvbox_sort_item(item, order):
    froms = item.get('vod_play_from') or ''
    urls = item.get('vod_play_url') or ''
    if not isinstance(froms, str) or not isinstance(urls, str):
        return
    if '$$$' not in froms:
        return
    parts_from = [f.strip() for f in froms.split('$$$')]
    parts_url = urls.split('$$$')
    if len(parts_from) != len(parts_url):
        return
    known = {f: i for i, f in enumerate(order)}
    subs = [p for p in _TVBOX_ORDER_SUB if p]
    sinks = [p for p in _TVBOX_SINK_SUB if p]
    unknown_base = len(order) + len(subs)
    def _tvbox_rank(f):
        for p in sinks:
            if p in f:
                return unknown_base + 1000
        if f in known:
            return known[f]
        for i, pat in enumerate(subs):
            if pat in f:
                return len(order) + i
        return unknown_base
    # 已知线路按 order（画质速度最优在前），未知线路稳定保持原序后置，
    # sink 命中的差线（4K 等）沉到最后但不删除。
    pairs = list(zip(parts_from, parts_url))
    pairs.sort(key=lambda p: _tvbox_rank(p[0]))
    if _TVBOX_LINE_CAP > 0 and len(pairs) > _TVBOX_LINE_CAP:
        pairs = pairs[: _TVBOX_LINE_CAP]
    item['vod_play_from'] = '$$$'.join(f for f, _ in pairs)
    item['vod_play_url'] = '$$$'.join(u for _, u in pairs)

def _tvbox_apply(cls):
    fn = getattr(cls, 'detailContent', None)
    if fn is None:
        return
    def wrapper(self, *a, _fn=fn, **k):
        res = _tvbox_filter_lines(_fn(self, *a, **k), _TVBOX_DROP_LINES)
        return _tvbox_sort_lines(res, _TVBOX_LINE_ORDER)
    setattr(cls, 'detailContent', wrapper)

_tvbox_apply(Spider)
