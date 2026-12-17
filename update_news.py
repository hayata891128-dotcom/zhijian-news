import json
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path


def google_feed(query):
    params = urllib.parse.urlencode({"q": query, "hl": "zh-TW", "gl": "TW", "ceid": "TW:zh-Hant"})
    return "https://news.google.com/rss/search?" + params


FEEDS = [
    ("中央社", "https://feeds.feedburner.com/rsscna/politics", "新聞"),
    ("中央社", "https://feeds.feedburner.com/rsscna/intworld", "新聞"),
    ("中央社", "https://feeds.feedburner.com/rsscna/local", "新聞"),
    ("中央社", "https://feeds.feedburner.com/rsscna/social", "新聞"),
    ("中央社", "https://feeds.feedburner.com/rsscna/finance", "財經"),
    ("中央社", "https://feeds.feedburner.com/rsscna/culture", "文化"),
    ("中央社", "https://feeds.feedburner.com/rsscna/lifehealth", "生活"),
    ("中央社", "https://feeds.feedburner.com/rsscna/technology", "新聞"),
    ("中央社", "https://feeds.feedburner.com/rsscna/sport", "新聞"),
    ("公視新聞", "https://about.pts.org.tw/rss/XML/newsfeed.xml", "新聞"),
    ("Yahoo新聞聚合", "https://tw.news.yahoo.com/archive/?format=rss", "新聞"),
    ("Google新聞聚合", google_feed("(中國 OR 大陸) (旅遊 OR 自由行 OR 旅行 OR 旅遊攻略)"), "旅遊"),
    ("Google新聞聚合", google_feed("(北京 OR 上海 OR 成都 OR 重慶 OR 西安) (旅遊 OR 景點 OR 自由行 OR 旅行)"), "旅遊"),
    ("Google新聞聚合", google_feed("(雲南 OR 大理 OR 麗江 OR 桂林 OR 張家界 OR 哈爾濱 OR 新疆) (旅遊 OR 景點 OR 旅行)"), "旅遊"),
    ("Google新聞聚合", google_feed("中國 (高鐵 OR 自由行 OR 旅遊簽證 OR 旅宿 OR 景區)"), "旅遊"),
]
OUT = Path(__file__).with_name("news.json")


def value(item, name):
    child = item.find(name)
    return (child.text or "").strip() if child is not None else ""


def classify(title, description, default):
    body = title + " " + description
    rules = {
        "財經": ("股", "財經", "經濟", "企業", "市場", "投資", "金融", "產業"),
        "旅遊": ("旅遊", "旅游", "旅行", "觀光", "景點", "景点", "旅宿", "行程", "攻略", "簽證", "签证", "自由行", "高鐵", "高铁", "航班", "文旅", "景區", "景区"),
        "藝術": ("藝術", "展覽", "美術", "設計", "劇場", "表演", "音樂", "電影"),
        "人文": ("人文", "歷史", "文學", "作家", "閱讀", "書店", "出版"),
        "文化": ("文化", "節慶", "文化部", "古蹟"),
    }
    for category, words in rules.items():
        if any(word in body for word in words):
            return category
    return default if default in {"新聞", "財經", "文化", "藝術", "旅遊", "人文"} else "新聞"


def published_date(raw):
    try:
        dt = parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError):
        return raw


articles, seen, statuses = [], set(), []
for default_source, url, default_category in FEEDS:
    before = len(articles)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PaperBetweenPersonalReader/1.0"})
        with urllib.request.urlopen(req, timeout=25) as response:
            root = ET.fromstring(response.read())
        for item in root.findall(".//item"):
            title, link = value(item, "title"), value(item, "link")
            if not title or not link or link in seen:
                continue
            seen.add(link)
            summary = value(item, "description")
            source = value(item, "source") or default_source
            category = classify(title, summary, value(item, "category") or default_category)
            image = ""
            enclosure = item.find("enclosure")
            if enclosure is not None and enclosure.get("type", "").startswith("image/"):
                image = enclosure.get("url", "")
            articles.append({"title": title, "summary": summary, "link": link,
                             "published": published_date(value(item, "pubDate")),
                             "category": category, "image": image, "source": source})
        statuses.append({"name": default_source, "ok": True, "items": len(articles) - before})
    except Exception as exc:
        statuses.append({"name": default_source, "ok": False, "error": str(exc)[:180]})

articles.sort(key=lambda x: x["published"], reverse=True)
payload = {"updatedAt": datetime.now(timezone.utc).isoformat(), "sources": statuses, "articles": articles[:300]}
OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {len(payload['articles'])} articles from {sum(s['ok'] for s in statuses)} feeds")
if not articles:
    raise SystemExit("No feeds returned articles")
