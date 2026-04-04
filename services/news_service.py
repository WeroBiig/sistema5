# services/news_service.py

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import List, Dict, Optional
import requests
import xml.etree.ElementTree as ET


@dataclass
class NewsItem:
    title: str
    source: str
    published_at: str
    summary: str
    category: str
    impact: str
    importance: int
    url: str


class NewsService:
    """
    Сервис загрузки и подготовки новостей.
    UI не должен работать с сетью напрямую.
    """

    DEFAULT_TIMEOUT = 10

    # На старте можно использовать RSS как простой и надёжный вариант.
    RSS_SOURCES = [
        {
            "name": "CoinDesk",
            "url": "https://www.coindesk.com/arc/outboundfeeds/rss/",
            "category": "market",
        },
        {
            "name": "Cointelegraph",
            "url": "https://cointelegraph.com/rss",
            "category": "market",
        },
    ]

    def get_news(self, limit: int = 20) -> List[Dict]:
        """
        Возвращает список новостей в едином формате.
        """
        items: List[NewsItem] = []

        for source in self.RSS_SOURCES:
            try:
                source_items = self._load_rss_source(
                    source_name=source["name"],
                    rss_url=source["url"],
                    default_category=source["category"],
                )
                items.extend(source_items)
            except Exception as exc:
                print(f"[NewsService] Ошибка загрузки {source['name']}: {exc}")

        unique_items = self._deduplicate(items)
        sorted_items = sorted(
            unique_items,
            key=lambda x: self._parse_datetime_safe(x.published_at),
            reverse=True,
        )

        return [asdict(item) for item in sorted_items[:limit]]

    def _load_rss_source(
        self,
        source_name: str,
        rss_url: str,
        default_category: str = "market",
    ) -> List[NewsItem]:
        response = requests.get(rss_url, timeout=self.DEFAULT_TIMEOUT)
        response.raise_for_status()

        root = ET.fromstring(response.content)
        result: List[NewsItem] = []

        for item in root.findall(".//item"):
            title = self._get_text(item, "title", "Без заголовка")
            link = self._get_text(item, "link", "")
            pub_date_raw = self._get_text(item, "pubDate", "")
            description = self._get_text(item, "description", "")

            published_at = self._normalize_pub_date(pub_date_raw)

            news_item = NewsItem(
                title=title.strip(),
                source=source_name,
                published_at=published_at,
                summary=self._clean_summary(description),
                category=default_category,
                impact="neutral",
                importance=5,
                url=link.strip(),
            )
            result.append(news_item)

        return result

    @staticmethod
    def _get_text(parent: ET.Element, tag: str, default: str = "") -> str:
        found = parent.find(tag)
        if found is None or found.text is None:
            return default
        return found.text

    @staticmethod
    def _clean_summary(text: str) -> str:
        if not text:
            return ""
        return text.replace("\n", " ").replace("\r", " ").strip()

    @staticmethod
    def _normalize_pub_date(pub_date_raw: str) -> str:
        if not pub_date_raw:
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            dt = parsedate_to_datetime(pub_date_raw)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def _parse_datetime_safe(value: str) -> datetime:
        try:
            return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
        except Exception:
            return datetime.min

    @staticmethod
    def _deduplicate(items: List[NewsItem]) -> List[NewsItem]:
        seen = set()
        unique_items: List[NewsItem] = []

        for item in items:
            key = (item.title.lower().strip(), item.url.strip())
            if key in seen:
                continue
            seen.add(key)
            unique_items.append(item)

        return unique_items