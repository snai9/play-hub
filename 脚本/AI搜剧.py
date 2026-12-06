# coding=utf-8
"""
AI搜剧 TVBox Python 爬虫
站点：http://dysou.de5.net/
"""
import re
import sys
import json
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.append('..')

try:
    from base.spider import Spider
except ImportError:
    import requests as _rq
    try:
        import urllib3
        urllib3.disable_warnings()
    except Exception:
        pass

    class _BaseSpider:
        def __init__(self):
            self._session = None

        @property
        def _sess(self):
            if self._session is None:
                self._session = _rq.Session()
                self._session.verify = False
                adapter = _rq.adapters.HTTPAdapter(
                    pool_connections=20, pool_maxsize=20, max_retries=0)
                self._session.mount('https://', adapter)
                self._session.mount('http://', adapter)
            return self._session

        def fetch(self, url, headers=None, **kw):
            timeout = kw.pop('timeout', 15)
            r = self._sess.get(url, headers=headers, timeout=timeout, **kw)
            r.encoding = 'utf-8'
            return r

        def log(self, *a, **kw):
            try:
                print("[dysou]", *a)
            except Exception:
                pass

    Spider = _BaseSpider


HOST = "http://dysou.de5.net"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# ============ 简介前缀 ============
INTRO_PREFIX = "🍊小橙子为您介绍剧情👉请不要相信视频中的广告，以免上当受骗！"

CLASSES = [
    {"type_id": "hot_movie", "type_name": "电影"},
    {"type_id": "hot_tv",    "type_name": "电视剧"},
    {"type_id": "variety",   "type_name": "综艺"},
    {"type_id": "jp",        "type_name": "短剧"},
    {"type_id": "dm",        "type_name": "动漫"},
]

# ============ 内联采集源 API ============
API_SITES = [
    {"key": "dyttzy",  "name": "天堂 HD",  "api": "http://caiji.dyttzyapi.com/api.php/provide/vod"},
    {"key": "heimuer", "name": "豪华 HD",  "api": "https://hhzyapi.com/api.php/provide/vod"},
    {"key": "ruyi",    "name": "如意 HD",  "api": "https://cj.rycjapi.com/api.php/provide/vod"},
    {"key": "bfzy",    "name": "暴风 HD",  "api": "https://bfzyapi.com/api.php/provide/vod"},
    {"key": "tyyszy",  "name": "天涯 HD",  "api": "https://tyyszy.com/api.php/provide/vod"},
    {"key": "ffzy",    "name": "非凡 HD",  "api": "http://ffzy5.tv/api.php/provide/vod"},
    {"key": "zy360",   "name": "360资源",  "api": "https://360zy.com/api.php/provide/vod"},
    {"key": "wolong",  "name": "西瓜 HD",  "api": "https://caiji.xgzyapi.com/api.php/provide/vod/"},
    {"key": "jisu",    "name": "极速 HD",  "api": "https://jszyapi.com/api.php/provide/vod"},
    {"key": "dbzy",    "name": "量子 HD",  "api": "https://cj.lziapi.com/api.php/providedown/vod/"},
    {"key": "mdzy",    "name": "魔都 HD",  "api": "https://mdzyapi.com/api.php/provide/vod/"},
    {"key": "wujin",   "name": "无尽 HD",  "api": "https://api.wujinapi.me/api.php/provide/vod"},
    {"key": "ikun",    "name": "新浪 HD",  "api": "https://api.xinlangapi.com/xinlangapi.php/provide/vod/"},
    {"key": "mzzy",    "name": "速播 HD",  "api": "https://subocj.com/api.php/provide/vod"},
]

SOURCE_NAME = {s["key"]: s["name"] for s in API_SITES}


class Spider(Spider):

    def getName(self):
        return "AI搜剧"

    def init(self, extend=""):
        try:
            self.extend = json.loads(extend) if extend else {}
        except Exception:
            self.extend = {}
        self.host = (self.extend.get("site") or HOST).rstrip("/")
        self.headers = {
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Referer": self.host + "/",
        }
        self.log("init: host=%s" % self.host)

    # ============ 工具 ============
    def _fix_url(self, url):
        if not url:
            return ""
        url = url.strip()
        if url.startswith("//"):
            return "http:" + url
        if url.startswith("http"):
            return url
        if url.startswith("/"):
            return self.host + url
        return self.host + "/" + url

    def _clean(self, s):
        if not s:
            return ""
        s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
        s = re.sub(r"<[^>]+>", "", s)
        s = (s.replace("&nbsp;", " ").replace("\xa0", " ")
              .replace("&amp;", "&").replace("&quot;", '"')
              .replace("&#39;", "'").replace("&lt;", "<").replace("&gt;", ">"))
        s = re.sub(r"[ \t\r\f\v]+", " ", s)
        s = re.sub(r"\n{2,}", "\n", s)
        return s.strip()

    def _fetch(self, url, timeout=20, extra_headers=None):
        try:
            h = dict(self.headers)
            if extra_headers:
                h.update(extra_headers)
            rsp = self.fetch(url, headers=h, timeout=timeout)
            if hasattr(rsp, "text"):
                return rsp.text or ""
            elif hasattr(rsp, "content"):
                return rsp.content.decode("utf-8", "ignore")
            return str(rsp)
        except Exception as e:
            self.log("fetch FAIL %s -> %s" % (url, e))
            return ""

    # ============ 详情页解析工具 ============
    def _parse_detail_html(self, html, fallback_name=""):
        """
        从详情页 HTML 里把年份、地区、类型、更新时间、导演、编剧、主演、豆瓣、简介都抓出来
        """
        result = {
            "title": fallback_name,
            "pic": "",
            "content": "",
            "year": "",
            "area": "",
            "type_name": "",
            "remarks": "",
            "director": "",
            "actor": "",
            "score": "",
        }

        # 标题
        m = re.search(r'<div class="detail-title">[\s\S]*?</i>\s*([^<]+?)\s*</div>', html)
        if m:
            result["title"] = self._clean(m.group(1))

        # 封面
        m = re.search(r'<img\s+src="([^"]+)"\s+class="detail-poster"', html)
        if m:
            result["pic"] = self._fix_url(m.group(1))

        # 简介
        m = re.search(r'<div class="detail-desc">([\s\S]*?)</div>', html)
        if m:
            result["content"] = self._clean(m.group(1))

        # 年份 / 地区： detail-badges 里前两个 span
        badges = re.findall(
            r'<span class="detail-badge"[^>]*>([^<]+)</span>', html)
        if len(badges) >= 1:
            result["year"] = self._clean(badges[0])
        if len(badges) >= 2:
            result["area"] = self._clean(badges[1])

        # 类型标签： detail-tags 里所有 detail-tag
        tags = re.findall(
            r'<span class="detail-tag"[^>]*>([^<]+)</span>', html)
        if tags:
            result["type_name"] = " / ".join(self._clean(t) for t in tags)

        # 更新时间：先找 "更新时间：" 后面的文本
        # 页面结构： <div style="...">更新时间：</div> <div style="...">2026-09-22 21:28:49</div>
        m = re.search(
            r'更新时间：\s*</div>\s*<div[^>]*>\s*([\d\-: ]+?)\s*</div>',
            html)
        if m:
            result["remarks"] = "更新：" + m.group(1).strip()
        else:
            # 兜底：找任何形如 2026-09-22 21:28:49 的时间
            m = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', html)
            if m:
                result["remarks"] = "更新：" + m.group(1)

        # 导演 / 编剧 / 主演 / 豆瓣：从 detail-info-list 里逐行找
        # 结构： <div><span class="info-label">导演：</span>姚晓峰</div>
        director = ""
        writer = ""
        actor = ""
        score = ""

        m = re.search(
            r'<span class="info-label">导演：</span>\s*([^<]*)', html)
        if m:
            director = self._clean(m.group(1))

        m = re.search(
            r'<span class="info-label">编剧：</span>\s*([^<]*)', html)
        if m:
            writer = self._clean(m.group(1))

        m = re.search(
            r'<span class="info-label">主演：</span>\s*([^<]*)', html)
        if m:
            actor = self._clean(m.group(1))

        m = re.search(
            r'<span class="info-label">豆瓣：</span>[\s\S]*?>([\d.]+分?)<',
            html)
        if m:
            score = self._clean(m.group(1))

        # 导演字段里把编剧也塞进去（TVBox 没有编剧字段）
        if director and writer:
            result["director"] = "%s / 编剧：%s" % (director, writer)
        elif director:
            result["director"] = director
        elif writer:
            result["director"] = "编剧：%s" % writer

        result["actor"] = actor
        result["score"] = score

        return result

    # ============ 首页 ============
    def homeContent(self, filter=False):
        return {"class": CLASSES, "filters": {}}

    def homeVideoContent(self):
        videos = []
        seen = set()
        for tid in ["hot_movie", "hot_tv"]:
            one = self.categoryContent(tid, "1", False, {})
            for v in one.get("list", []):
                if v["vod_id"] in seen:
                    continue
                seen.add(v["vod_id"])
                videos.append(v)
        return {"list": videos}

    # ============ 分类（AJAX JSON） ============
    def categoryContent(self, tid, pg, filter, extend):
        page = int(pg) if pg else 1
        url = "%s/%s.php?ajax=1&page=%d" % (self.host, tid, page)
        self.log("category: %s" % url)

        text = self._fetch(url)
        if not text:
            return {"list": [], "page": page, "pagecount": 1, "limit": 24, "total": 0}

        try:
            data = json.loads(text)
        except Exception as e:
            self.log("category json fail: %s" % e)
            return {"list": [], "page": page, "pagecount": 1, "limit": 24, "total": 0}

        items = data.get("list") or []
        videos = []
        for item in items:
            title = (item.get("title") or "").strip()
            if not title:
                continue
            poster = item.get("poster") or ""
            if poster.startswith("http"):
                pic = "%s/image_proxy.php?url=%s" % (
                    self.host, urllib.parse.quote(poster, safe=""))
            else:
                pic = self._fix_url(poster)

            videos.append({
                "vod_id": title,
                "vod_name": title,
                "vod_pic": pic,
                "vod_remarks": item.get("rate") or "",
            })

        has_more = len(videos) >= 12
        pagecount = page + 1 if has_more else page

        self.log("category 得到 %d 条" % len(videos))
        return {
            "list": videos,
            "page": page,
            "pagecount": pagecount,
            "limit": 24,
            "total": pagecount * 24,
        }

    # ============ 搜索 ============
    def _search_one(self, site, keyword):
        url = site["api"] + "?ac=detail&wd=" + urllib.parse.quote(keyword) + "&pg=1"
        try:
            rsp = self.fetch(url, headers={
                "User-Agent": UA,
                "Referer": site["api"],
                "Accept": "application/json,*/*",
            }, timeout=8)
            text = rsp.text if hasattr(rsp, "text") else str(rsp)
            data = json.loads(text)
            items = data.get("list") or []
            out = []
            for item in items:
                name = (item.get("vod_name") or "").strip()
                if not name:
                    continue
                out.append({
                    "vod_id": "%s|%s|%s" % (site["key"],
                                              str(item.get("vod_id") or ""),
                                              name),
                    "vod_name": name,
                    "vod_pic": item.get("vod_pic") or "",
                    "vod_remarks": item.get("vod_remarks") or "",
                    "source": site["key"],
                    "source_name": site["name"],
                    "vod_time": item.get("vod_time") or "",
                })
            return out
        except Exception as e:
            self.log("  search %s fail: %s" % (site["key"], e))
            return []

    def searchContent(self, key, quick, pg="1"):
        page = int(pg) if pg else 1
        self.log("search: %s" % key)

        all_results = []
        with ThreadPoolExecutor(max_workers=8) as ex:
            futures = [ex.submit(self._search_one, s, key) for s in API_SITES]
            for f in as_completed(futures, timeout=12):
                try:
                    all_results.extend(f.result())
                except Exception:
                    pass

        seen = set()
        unique = []
        for item in all_results:
            k = item["vod_name"] + "_" + item["source"]
            if k in seen:
                continue
            seen.add(k)
            unique.append(item)

        def _t(x):
            v = x.get("vod_time") or ""
            try:
                return time.mktime(time.strptime(v, "%Y-%m-%d %H:%M:%S"))
            except Exception:
                return 0
        unique.sort(key=_t, reverse=True)

        for item in unique:
            pic = item.get("vod_pic") or ""
            if pic.startswith("http"):
                item["vod_pic"] = "%s/image_proxy.php?url=%s" % (
                    self.host, urllib.parse.quote(pic, safe=""))
            else:
                item["vod_pic"] = self._fix_url(pic)

        limit = 24
        total = len(unique)
        pagecount = max(1, (total + limit - 1) // limit)
        start = (page - 1) * limit
        end = start + limit

        self.log("search 共 %d 条" % total)
        return {
            "list": unique[start:end],
            "page": page,
            "pagecount": pagecount,
            "limit": limit,
            "total": total,
        }

    def searchContentPage(self, key, quick, pg="1"):
        return self.searchContent(key, quick, pg)

    # ============ 详情 ============
    def detailContent(self, ids):
        if not ids:
            return {"list": []}
        vod_id = str(ids[0])

        if "|" in vod_id:
            parts = vod_id.split("|", 2)
            source, raw_id, name = parts[0], parts[1], parts[2]
            return self._detail_by_source(source, raw_id, name)
        else:
            return self._detail_by_name(vod_id)

    def _detail_by_name(self, name):
        """抓 detail.php?wd=xxx 页面"""
        url = "%s/detail.php?wd=%s" % (self.host, urllib.parse.quote(name))
        self.log("detail: %s" % url)
        html = self._fetch(url)
        if not html:
            return {"list": []}

        info = self._parse_detail_html(html, fallback_name=name)

        # 简介加前缀
        if info["content"]:
            content = INTRO_PREFIX + "\n" + info["content"]
        else:
            content = INTRO_PREFIX

        # 从页面里拿第一个 play.php 按钮的 source + id
        m = re.search(
            r'href="play\.php\?source=([^&]+)&id=([^&]+)&from=([^&]+)&episode=\d+"',
            html)
        if not m:
            return {"list": [{
                "vod_id": name,
                "vod_name": info["title"],
                "vod_pic": info["pic"],
                "vod_content": content,
                "vod_year": info["year"],
                "vod_area": info["area"],
                "vod_remarks": info["remarks"],
                "type_name": info["type_name"],
                "vod_director": info["director"],
                "vod_actor": info["actor"],
                "vod_score": info["score"],
                "vod_play_from": "",
                "vod_play_url": "",
            }]}

        source = m.group(1)
        raw_id = m.group(2)

        play_info = self._fetch_source_concurrent(info["title"], raw_id, "")

        return {"list": [{
            "vod_id": name,
            "vod_name": info["title"],
            "vod_pic": info["pic"],
            "vod_content": content,
            "vod_year": info["year"],
            "vod_area": info["area"],
            "vod_remarks": info["remarks"],
            "type_name": info["type_name"],
            "vod_director": info["director"],
            "vod_actor": info["actor"],
            "vod_score": info["score"],
            "vod_play_from": play_info["from"],
            "vod_play_url": play_info["url"],
        }]}

    def _detail_by_source(self, source, raw_id, name):
        """搜索进来的，用 source + raw_id"""
        # 先拿详情页 HTML（用片名查），抓完整元信息
        info = None
        if name:
            url = "%s/detail.php?wd=%s" % (self.host, urllib.parse.quote(name))
            self.log("detail: %s" % url)
            html = self._fetch(url)
            if html:
                info = self._parse_detail_html(html, fallback_name=name)

        # 兜底：直接从采集源拿一条
        if not info or not info["title"]:
            src_info = self._fetch_from_source(source, raw_id)
            if src_info:
                info = {
                    "title": src_info.get("vod_name") or name,
                    "pic": self._fix_url(src_info.get("vod_pic") or ""),
                    "content": self._clean(src_info.get("vod_content") or ""),
                    "year": src_info.get("vod_year") or "",
                    "area": src_info.get("vod_area") or "",
                    "type_name": src_info.get("type_name") or "",
                    "remarks": src_info.get("vod_remarks") or "",
                    "director": src_info.get("vod_director") or "",
                    "actor": src_info.get("vod_actor") or "",
                    "score": src_info.get("vod_score") or "",
                }

        if not info:
            info = {
                "title": name, "pic": "", "content": "",
                "year": "", "area": "", "type_name": "",
                "remarks": "", "director": "", "actor": "", "score": "",
            }

        # 简介加前缀
        if info["content"]:
            content = INTRO_PREFIX + "\n" + info["content"]
        else:
            content = INTRO_PREFIX

        # 用目标站接口拿播放源
        play_info = self._fetch_source_concurrent(info["title"], raw_id, "")

        return {"list": [{
            "vod_id": "%s|%s|%s" % (source, raw_id, info["title"]),
            "vod_name": info["title"],
            "vod_pic": info["pic"],
            "vod_content": content,
            "vod_year": info["year"],
            "vod_area": info["area"],
            "vod_remarks": info["remarks"],
            "type_name": info["type_name"],
            "vod_director": info["director"],
            "vod_actor": info["actor"],
            "vod_score": info["score"],
            "vod_play_from": play_info["from"],
            "vod_play_url": play_info["url"],
        }]}

    def _fetch_from_source(self, source_key, raw_id):
        site = next((s for s in API_SITES if s["key"] == source_key), None)
        if not site:
            return None
        url = site["api"] + "?ac=detail&ids=" + urllib.parse.quote(str(raw_id))
        try:
            rsp = self.fetch(url, headers={
                "User-Agent": UA, "Referer": site["api"]}, timeout=10)
            text = rsp.text if hasattr(rsp, "text") else str(rsp)
            data = json.loads(text)
            if data.get("list"):
                return data["list"][0]
        except Exception as e:
            self.log("fetch_from_source fail: %s" % e)
        return None

    def _fetch_source_concurrent(self, vod_name, vod_id, vod_type):
        url = "%s/api/source_concurrent.php?vod_name=%s&vod_id=%s&type=%s" % (
            self.host, urllib.parse.quote(vod_name),
            urllib.parse.quote(str(vod_id)),
            urllib.parse.quote(vod_type or ""))
        self.log("source_concurrent: %s" % url[:120])

        try:
            rsp = self.fetch(url, headers={
                "User-Agent": UA,
                "Referer": self.host + "/",
                "X-Requested-With": "XMLHttpRequest",
            }, timeout=25)
            text = rsp.text if hasattr(rsp, "text") else str(rsp)
            data = json.loads(text)
        except Exception as e:
            self.log("source_concurrent fail: %s" % e)
            return {"from": "", "url": ""}

        if data.get("code") != 200 or not data.get("data"):
            return {"from": "", "url": ""}

        src_map = data["data"]
        from_list = []
        url_list = []

        for src_key, src_data in src_map.items():
            play_lists = src_data.get("play_lists") or {}
            for from_key, eps in play_lists.items():
                if not isinstance(eps, list) or not eps:
                    continue
                m3u8_eps = [e for e in eps
                            if isinstance(e.get("url"), str)
                            and ".m3u8" in e["url"].lower()]
                if not m3u8_eps:
                    continue

                line_name = SOURCE_NAME.get(src_key, src_key)
                ep_strs = []
                for ep in m3u8_eps:
                    ep_name = ep.get("name") or "正片"
                    ep_url = ep.get("url") or ""
                    if not ep_url:
                        continue
                    ep_strs.append("%s$%s|%s" % (ep_name, src_key, ep_url))

                if not ep_strs:
                    continue

                from_list.append(line_name)
                url_list.append("#".join(ep_strs))

        self.log("source_concurrent: %d 条线路" % len(from_list))
        return {"from": "$$$".join(from_list), "url": "$$$".join(url_list)}

    # ============ 播放 ============
    def playerContent(self, flag, id, vipFlags):
        url = id
        if "|" in url:
            url = url.split("|", 1)[1]
        url = self._fix_url(url)

        self.log("player: %s" % url[:120])

        return {
            "parse": 0,
            "playUrl": "",
            "url": url,
            "header": {
                "User-Agent": UA,
                "Referer": self.host + "/",
            },
        }

    def isVideoFormat(self, url):
        return ".m3u8" in url or ".mp4" in url or url.startswith("http")

    def manualVideoCheck(self):
        return False

    def destroy(self):
        pass

    def close(self):
        self.destroy()



# ---- TVBox 本地线路过滤（自动生成，勿改） ----
_TVBOX_DROP_LINES = ["360资源", "如意 HD", "无尽 HD", "极速 HD", "西瓜 HD", "豪华 HD", "速播 HD", "非凡 HD", "魔都 HD"]
_TVBOX_LINE_ORDER = ["如意 HD", "魔都 HD", "非凡 HD", "西瓜 HD", "无尽 HD", "360资源", "豪华 HD", "极速 HD", "速播 HD"]
_TVBOX_DROP_SUB = []
_TVBOX_ORDER_SUB = []
_TVBOX_SINK_SUB = []
_TVBOX_LINE_CAP = 4
_TVBOX_ZY_CDN = ["ffzy", "feifei", "yzzy", "cdnlz", "lzzy", "lzcdn", "lz-cdn", "bfzy", "rrcdnbf", "fengbao", "ffvip", "7bbffvip", "modujx", "modudm", "mujizybf", "jisuzy", "jisuzyv", "zuidazy", "wsyzym3u8", "xluuss", "bfvvs", "dytt", "phimgood", "ryiplay", "ryplay", "ruyijx", "gsuus", "guangsuzy", "maowushi", "ukuzi", "niuniuzy", "rstu6", "mzm3u8", "ppqrrs", "qqqrst", "hhuus", "bdzybf", "bfikuncdn", "wlcdn88", "dious", "ly166", "xgplay13", "taopianplay", "kuktxu", "2767.org", "892539"]
_TVBOX_ZY_API = "/api\\.php/(provide|providedown)|/inc/api_mac|provide/vod|providedown/vod"
_TVBOX_ZY_KW = ["量子", "非凡", "暴风", "魔都", "极速", "最大", "蜗牛", "影库", "红牛", "新浪", "光速", "如意", "卧龙", "无界", "人尽", "牛牛", "猫屋", "电影天堂", "天堂", "4K资源", "索尼", "无尽", "魔爪", "猫眼", "快车", "百度", "ikun", "速播", "站外", "西瓜", "淘宝片", "天空", "卧龙", "拍律", "xiguam3u8", "ikm3u8", "tpm3u8", "rym3u8", "taopian"]
_TVBOX_ZY_NEG = ["官方", "自营", "自有", "正版"]
_TVBOX_PN_FLAGS = ["腾讯", "腾讯视频", "qq", "爱奇艺", "爱奇艺视频", "iqiyi", "qiyi", "优酷", "优酷视频", "youku", "芒果TV", "芒果", "mgtv", "哔哩哔哩", "B站", "bilibili", "搜狐视频", "乐视视频", "PPTV", "咪咕视频", "央视频", "华数"]
_TVBOX_PN_HOSTS = ["v.qq.com", "film.qq.com", "iqiyi.com", "qiyipic.com", "youku.com", "mgtv.com", "bilibili.com", "b23.tv", "sohu.com", "le.com", "pptv.com", "miguvideo.com", "cntv.cn", "wasu.com"]
import re

def _tvbox_host_of(url):
    m = re.match(r'https?://([^/?]+)', str(url or ''))
    return m.group(1).split(':')[0].lower() if m else ''

def _tvbox_is_structural(url, flag=''):
    # 资源站线路（CDN/采集API/线路名关键词）与需解析平台线路（平台播放页）
    # 运行时判定：采样之外的线路靠签名兑底；否定词只压线路名正向信号。
    u = str(url or '')
    f = str(flag or '')
    if _TVBOX_ZY_API and re.search(_TVBOX_ZY_API, u):
        return True
    host = _tvbox_host_of(u)
    if host:
        for kw in _TVBOX_ZY_CDN:
            if kw in host:
                return True
        for h in _TVBOX_PN_HOSTS:
            if host == h or host.endswith('.' + h):
                return True
    for neg in _TVBOX_ZY_NEG:
        if neg and neg in f:
            return False
    for kw in _TVBOX_ZY_KW:
        if kw and kw in f:
            return True
    fl = f.lower()
    for name in _TVBOX_PN_FLAGS:
        if name.lower() in fl:
            return True
    return False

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
    keep = [(f, u) for f, u in zip(parts_from, parts_url) if f not in drop and not any(s in f for s in _TVBOX_DROP_SUB) and not _tvbox_is_structural(u, f)]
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
