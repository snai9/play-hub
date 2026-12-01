#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import re
import json
import base64
import html as html_lib
import urllib.request
import urllib.parse
import http.cookiejar
import gzip
import zlib
import ssl

try:
    from base.spider import Spider as SpiderBase
except ImportError:
    class SpiderBase(object):
        pass

def format_remarks(brand="ZakaTV", meta=""):
    clean_meta = str(meta or "").strip()
    clean_meta = re.sub(r"[\r\n\t]+", " ", clean_meta).strip()
    if clean_meta:
        return "%s | %s" % (brand, clean_meta)
    return brand

class Spider(SpiderBase):
    def __init__(self):
        super(Spider, self).__init__()
        self.domains = [
            "https://k1.dajiji.us.cc",
            "https://ccc.djj88.sbs",
            "https://dajiji.sbs",
            "https://k2.dajiji.us.cc"
        ]
        self.currentDomain = self.domains[0]
        self.tgGroup = "https://t.me/+3t5XRPPo9mlkZDRl"
        self.brandActor = "📺TG群: https://t.me/+3t5XRPPo9mlkZDRl"
        self.brandDirector = "📺ZakaTV"
        self._ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"

        self.ctx = ssl.create_default_context()
        self.ctx.check_hostname = False
        self.ctx.verify_mode = ssl.CERT_NONE
        try:
            self.ctx.set_ciphers("DEFAULT@SECLEVEL=1")
        except Exception:
            pass

        self.cj = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.cj),
            urllib.request.HTTPSHandler(context=self.ctx)
        )

    def init(self, extend=""):
        return {}

    def isVideoFormat(self, url):
        low = (url or "").lower()
        return any(k in low for k in (".m3u8", ".mp4", ".flv", ".mkv", ".avi", ".ts"))

    def manualVideoCheck(self):
        return False

    def _dict(self, v):
        if isinstance(v, dict):
            return v
        if isinstance(v, (str, bytes)):
            try:
                d = json.loads(v)
                return d if isinstance(d, dict) else {}
            except Exception:
                return {}
        return {}

    def _list(self, v):
        if isinstance(v, (list, tuple)):
            return [str(i) for i in v]
        if isinstance(v, (str, bytes)):
            try:
                d = json.loads(v)
                if isinstance(d, (list, tuple)):
                    return [str(i) for i in d]
            except Exception:
                pass
            return [str(v)]
        return []

    def _is_valid_html(self, html_text):
        if not html_text or len(html_text) < 300:
            return False
        block_keywords = ("发布页", "enter-link", "enter-maomi", "点击进入", "Just a moment...", "Attention Required")
        for kw in block_keywords:
            if kw in html_text:
                return False
        return True

    def _clean_url(self, raw_url):
        if not raw_url:
            return ""
        unquoted = urllib.parse.unquote(raw_url)
        parts = urllib.parse.urlsplit(unquoted)
        path = urllib.parse.quote(parts.path, safe="/:@&=+$,?#")
        query = urllib.parse.quote(parts.query, safe="/:@&=+$,?#")
        return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path, query, parts.fragment))

    def _fetch_safe(self, path, referer="", headers_extra=None, raw_bytes=False):
        candidates = [self.currentDomain] + [d for d in self.domains if d != self.currentDomain]

        for domain in candidates:
            if path.startswith("http://") or path.startswith("https://"):
                target_url = self._clean_url(path)
            else:
                target_url = self._clean_url(domain + path if path.startswith("/") else (domain + "/" + path))

            headers = {
                "User-Agent": self._ua,
                "Referer": referer if referer else (domain + "/"),
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                "Connection": "close"
            }
            if headers_extra:
                headers.update(headers_extra)

            try:
                req = urllib.request.Request(target_url, headers=headers)
                with self.opener.open(req, timeout=12) as resp:
                    code = resp.getcode()
                    if code != 200:
                        continue

                    final_url = resp.geturl()
                    raw = resp.read()
                    if raw.startswith(b"\x1f\x8b"):
                        raw = gzip.decompress(raw)
                    elif getattr(resp, "headers", {}).get("Content-Encoding") == "deflate":
                        try:
                            raw = zlib.decompress(raw)
                        except Exception:
                            raw = zlib.decompress(raw, -zlib.MAX_WBITS)

                    if raw_bytes:
                        return {"code": code, "bytes": raw, "text": "", "err": ""}

                    try:
                        text = raw.decode("utf-8")
                    except Exception:
                        try:
                            text = raw.decode("gbk")
                        except Exception:
                            text = raw.decode("latin1", errors="ignore")

                    if not (path.startswith("http://") or path.startswith("https://")):
                        if not self._is_valid_html(text):
                            continue

                    parts = urllib.parse.urlsplit(final_url)
                    real_base = "%s://%s" % (parts.scheme, parts.netloc)
                    if real_base and real_base.startswith("http") and real_base != self.currentDomain:
                        self.currentDomain = real_base
                        if real_base not in self.domains:
                            self.domains.insert(0, real_base)

                    return {"code": code, "text": text, "bytes": raw, "err": ""}
            except Exception:
                continue

        return {"code": -1, "text": "", "bytes": b"", "err": "请求失败"}

    def _parse_cards(self, html_text):
        blocks = re.findall(r'(<div[^>]*class=["\'][^"\']*news-thumb[^"\']*["\'][^>]*>[\s\S]*?</div>)', html_text, re.I)
        if not blocks:
            blocks = re.findall(r'(<a[^>]+href=["\'][^"\']*/s/\d+\.htm["\'][^>]*>[\s\S]*?</a>)', html_text, re.I)

        video_list = []
        seen_ids = set()

        for block in blocks:
            href_m = re.search(r'href=["\']([^"\']*/s/(\d+)\.htm)["\']', block, re.I)
            if not href_m:
                continue

            v_href = href_m.group(1).strip()
            vid = href_m.group(2).strip()
            if vid in seen_ids:
                continue

            title = ""
            title_m = re.search(r'title=["\']([^"\']+)["\']', block, re.I)
            if title_m:
                title = title_m.group(1).strip()
            if not title:
                alt_m = re.search(r'alt=["\']([^"\']+)["\']', block, re.I)
                if alt_m:
                    title = alt_m.group(1).strip()
            if not title:
                title = re.sub(r'<[^>]+>', '', block).strip()

            title = re.sub(r'\s+', ' ', title)
            if not title or len(title) <= 1:
                continue

            seen_ids.add(vid)

            pic = ""
            img_m = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', block, re.I)
            if img_m:
                raw_pic = img_m.group(1).strip()
                if "url=" in raw_pic:
                    param_url = raw_pic.split("url=", 1)[-1]
                    pic = urllib.parse.unquote(param_url)
                else:
                    pic = raw_pic

            if pic.startswith("//"):
                pic = "https:" + pic
            elif pic.startswith("/"):
                pic = self.currentDomain + pic

            remarks = format_remarks("ZakaTV", "高清")

            video_list.append({
                "vod_id": vid,
                "vod_name": title,
                "vod_pic": pic,
                "vod_remarks": remarks,
                "style": {"type": "rect", "ratio": 1.78}
            })

        return video_list

    def homeContent(self, filter=False):
        classes = [
            {"type_name": "91探花", "type_id": "91探花"},
            {"type_name": "国产色情", "type_id": "国产色情"},
            {"type_name": "主播直播", "type_id": "主播直播"},
            {"type_name": "自拍偷拍", "type_id": "自拍偷拍"},
            {"type_name": "萝莉少女", "type_id": "萝莉少女"},
            {"type_name": "网曝门", "type_id": "网曝门"},
            {"type_name": "网红流出", "type_id": "网红流出"},
            {"type_name": "Cosplay", "type_id": "cosplay"},
            {"type_name": "素人自拍", "type_id": "素人自拍"},
            {"type_name": "强奸乱伦", "type_id": "强奸乱伦"},
            {"type_name": "日本精品", "type_id": "日本精品"},
            {"type_name": "亚洲有码", "type_id": "亚洲有码"},
            {"type_name": "多人多P", "type_id": "多人多P"}
        ]

        res = self._fetch_safe("/")
        rec_list = self._parse_cards(res.get("text", ""))

        return {
            "class": classes,
            "list": rec_list,
            "style": {"type": "rect", "ratio": 1.78}
        }

    def homeVideoContent(self):
        res = self._fetch_safe("/")
        return {"list": self._parse_cards(res.get("text", ""))}

    def categoryContent(self, tid, pg, filter=False, extend=None, *args, **kwargs):
        try:
            page_num = max(1, int(str(pg).strip() or 1))
        except Exception:
            page_num = 1

        clean_slug = urllib.parse.unquote(str(tid).strip("/"))
        clean_slug = clean_slug.replace("s/category/", "").replace("category/", "").strip("/")

        if page_num == 1:
            target_path = "/s/category/%s/" % clean_slug
        else:
            target_path = "/s/category/%s/page/%d/" % (clean_slug, page_num)

        res = self._fetch_safe(target_path)
        vods = self._parse_cards(res.get("text", ""))

        return {
            "page": page_num,
            "pagecount": 99,
            "limit": 20,
            "total": 999,
            "list": vods,
            "style": {"type": "rect", "ratio": 1.78}
        }

    def detailContent(self, ids):
        raw_id = self._list(ids)[0] if self._list(ids) else ""
        if not raw_id:
            return {"list": []}

        detail_path = "/s/%s.htm" % raw_id
        res = self._fetch_safe(detail_path)
        html_text = res.get("text", "")

        t_m = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', html_text, re.I)
        vod_title = re.sub(r'<[^>]+>', '', t_m.group(1)).strip() if t_m else "精彩视频"

        final_stream = ""
        ifr_m = re.search(r'<iframe[^>]+src=["\']([^"\']+)["\']', html_text, re.I)
        if ifr_m:
            ifr_src = ifr_m.group(1).strip()
            if "url=" in ifr_src:
                extracted = ifr_src.split("url=", 1)[-1]
                final_stream = urllib.parse.unquote(extracted)
            elif ".m3u8" in ifr_src or ".mp4" in ifr_src:
                final_stream = ifr_src

        if not final_stream:
            m_stream = re.search(r'["\'](https?://[^\s"\'<>]+\.(?:m3u8|mp4)[^\s"\'<>]*)["\']', html_text)
            if m_stream:
                final_stream = m_stream.group(1)

        if not final_stream:
            v_tag = re.search(r'<video[^>]+src=["\']([^"\']+\.(?:m3u8|mp4)[^\s"\'<>]*)["\']', html_text, re.I)
            if v_tag:
                final_stream = v_tag.group(1).strip()

        if not final_stream:
            final_stream = detail_path

        full_desc = (
            "【🔥 官方交流群: %s】\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "Zaka专线 极速硬解"
        ) % self.tgGroup

        remarks = format_remarks("ZakaTV", "正片")

        return {
            "list": [{
                "vod_id": raw_id,
                "vod_name": vod_title,
                "vod_pic": "",
                "vod_actor": self.brandActor,
                "vod_director": self.brandDirector,
                "vod_remarks": remarks,
                "vod_content": full_desc,
                "vod_play_from": "Zaka专线",
                "vod_play_url": "正片$%s" % final_stream
            }]
        }

    def playerContent(self, flag, id, vipFlags):
        url = str(id).strip()

        if not self.isVideoFormat(url) and not url.startswith("http"):
            res = self._fetch_safe(url)
            html = res.get("text", "")
            ifr_m = re.search(r'<iframe[^>]+src=["\']([^"\']+)["\']', html, re.I)
            if ifr_m and "url=" in ifr_m.group(1):
                url = urllib.parse.unquote(ifr_m.group(1).split("url=", 1)[-1])
            else:
                m = re.search(r'["\'](https?://[^\s"\'<>]+\.(?:m3u8|mp4)[^\s"\'<>]*)["\']', html)
                if m:
                    url = m.group(1)

        play_headers = {
            "User-Agent": self._ua,
            "Accept": "*/*",
            "Connection": "keep-alive"
        }

        return {
            "parse": 0,
            "playUrl": "",
            "url": url,
            "header": json.dumps(play_headers)
        }

    def searchContent(self, key, quick, pg="1"):
        try:
            page_num = max(1, int(str(pg).strip() or 1))
        except Exception:
            page_num = 1

        if not key:
            return {"list": []}

        encoded_key = urllib.parse.quote(str(key))
        if page_num == 1:
            search_path = "/?s=%s" % encoded_key
        else:
            search_path = "/page/%d/?s=%s" % (page_num, encoded_key)

        res = self._fetch_safe(search_path)
        vods = self._parse_cards(res.get("text", ""))

        return {
            "page": page_num,
            "pagecount": 99,
            "limit": 20,
            "total": 999,
            "list": vods,
            "style": {"type": "rect", "ratio": 1.78}
        }



# ---- TVBox 本地线路过滤（自动生成，勿改） ----
_TVBOX_DROP_LINES = []
_TVBOX_LINE_ORDER = ["Zaka专线"]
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
