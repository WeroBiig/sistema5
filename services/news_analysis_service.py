# services/news_analysis_service.py

from __future__ import annotations

from typing import List, Dict


class NewsAnalysisService:
    """
    Сервис анализа новостей.
    Определяет:
    - влияние новости
    - важность
    - общую сводку по новостному фону
    """

    BULLISH_KEYWORDS = [
        "approval", "approved", "adoption", "inflow", "partnership",
        "growth", "buy", "bullish", "institutional", "launch", "etf"
    ]

    BEARISH_KEYWORDS = [
        "ban", "lawsuit", "hack", "outflow", "crash", "bearish",
        "fraud", "attack", "liquidation", "risk", "decline"
    ]

    HIGH_IMPORTANCE_KEYWORDS = [
        "sec", "etf", "fed", "binance", "blackrock", "bitcoin",
        "regulation", "lawsuit", "hack", "institutional"
    ]

    def analyze_news_list(self, news_list: List[Dict]) -> List[Dict]:
        analyzed = []

        for item in news_list:
            text = f"{item.get('title', '')} {item.get('summary', '')}".lower()

            impact = self._detect_impact(text)
            importance = self._detect_importance(text)

            item["impact"] = impact
            item["importance"] = importance
            analyzed.append(item)

        return analyzed

    def build_summary(self, news_list: List[Dict]) -> str:
        if not news_list:
            return "Новостной фон отсутствует."

        bullish = sum(1 for item in news_list if item.get("impact") == "bullish")
        bearish = sum(1 for item in news_list if item.get("impact") == "bearish")
        neutral = sum(1 for item in news_list if item.get("impact") == "neutral")
        important = sum(1 for item in news_list if item.get("importance", 0) >= 8)

        if bullish > bearish:
            tone = "Преобладает умеренно положительный новостной фон."
        elif bearish > bullish:
            tone = "Преобладает умеренно отрицательный новостной фон."
        else:
            tone = "Новостной фон смешанный, без явного доминирования."

        return (
            f"{tone}\n"
            f"Положительных новостей: {bullish}\n"
            f"Отрицательных новостей: {bearish}\n"
            f"Нейтральных новостей: {neutral}\n"
            f"Важных новостей: {important}"
        )

    def _detect_impact(self, text: str) -> str:
        bullish_score = sum(1 for word in self.BULLISH_KEYWORDS if word in text)
        bearish_score = sum(1 for word in self.BEARISH_KEYWORDS if word in text)

        if bullish_score > bearish_score:
            return "bullish"
        if bearish_score > bullish_score:
            return "bearish"
        return "neutral"

    def _detect_importance(self, text: str) -> int:
        score = 5
        for word in self.HIGH_IMPORTANCE_KEYWORDS:
            if word in text:
                score += 1
        return min(score, 10)