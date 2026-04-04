import os
from openai import OpenAI


class AIService:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=api_key) if api_key else None

    def build_prompt(self, market_summary: str) -> str:
        return f"""
Ты аналитик криптовалютного рынка.

Проанализируй рыночную сводку и дай ответ в 4 блоках:
1. Общая картина рынка
2. Кто доминирует: покупатели или продавцы
3. Есть ли признаки активности крупных игроков
4. Краткий вывод по текущей ситуации

Пиши строго по данным, без фантазий.

Рыночная сводка:
{market_summary}
""".strip()

    def build_news_prompt(self, news_summary: str, news_items_text: str) -> str:
        return f"""
Ты аналитик криптовалютного рынка.

Ниже дана сводка новостного фона и список новостей по крипторынку.

Сделай аналитический вывод строго по этим данным.
Не выдумывай факты, не добавляй внешние данные, не фантазируй.

Дай ответ в 5 блоках:
1. Общая картина новостного фона
2. Какой сентимент преобладает: bullish, bearish или neutral
3. Какие темы сейчас главные
4. Какие риски и драйверы движения цены видны по новостям
5. Краткий практический вывод для наблюдения за рынком

Сводка новостного фона:
{news_summary}

Список новостей:
{news_items_text}
""".strip()

    def build_global_futures_prompt(
        self,
        demand_supply_summary: str,
        demand_supply_ai: str,
        news_summary: str,
        news_ai: str,
    ) -> str:
        return f"""
Ты профессиональный аналитик по торговле BTC/USDT futures.

Ниже переданы данные из двух аналитических модулей:
1. Спрос и предложение
2. Новости и информационный фон

Также переданы отдельные AI-выводы по каждому модулю.

Твоя задача:
- сделать общий аналитический вывод именно для торговли фьючерсами на Bitcoin;
- опираться только на переданные данные;
- не добавлять внешние факты;
- не выдумывать информацию;
- не писать абстрактно;
- не давать финансовых гарантий.

Дай ответ строго в 8 блоках:

1. Общая рыночная картина
2. Что показывает модуль спроса и предложения
3. Что показывает новостной фон
4. Совокупная интерпретация
5. Приоритетный торговый сценарий: LONG / SHORT / WAIT
6. Что должно подтвердить вход
7. Что отменяет сценарий или повышает риск
8. Краткий практический вывод для наблюдения за BTC futures

Данные модуля "Спрос и предложение":
{demand_supply_summary}

AI-анализ модуля "Спрос и предложение":
{demand_supply_ai}

Данные модуля "Новости":
{news_summary}

AI-анализ модуля "Новости":
{news_ai}
""".strip()

    def get_analysis(self, market_summary: str) -> str:
        if not market_summary.strip():
            return "Нет данных для ИИ-анализа."

        if self.client is None:
            return self.get_fallback_analysis(
                market_summary,
                "Не задан OPENAI_API_KEY"
            )

        prompt = self.build_prompt(market_summary)

        try:
            response = self.client.responses.create(
                model="gpt-5.4",
                input=prompt,
            )
            text = response.output_text.strip()
            return text if text else "ИИ не вернул текстовый ответ."
        except Exception as e:
            return self.get_fallback_analysis(market_summary, str(e))

    def get_news_analysis(self, news_list: list, news_summary: str = "") -> str:
        if not news_list:
            return "Нет новостей для ИИ-анализа."

        news_items_text = self._format_news_for_prompt(news_list)

        if self.client is None:
            return self._build_news_fallback(
                news_summary,
                news_items_text,
                "Не задан OPENAI_API_KEY"
            )

        prompt = self.build_news_prompt(news_summary, news_items_text)

        try:
            response = self.client.responses.create(
                model="gpt-5.4",
                input=prompt,
            )
            text = response.output_text.strip()
            return text if text else "ИИ не вернул текстовый ответ."
        except Exception as e:
            return self._build_news_fallback(news_summary, news_items_text, str(e))

    def get_global_futures_analysis(
        self,
        demand_supply_summary: str,
        demand_supply_ai: str,
        news_summary: str,
        news_ai: str,
    ) -> str:
        if not any([
            demand_supply_summary.strip(),
            demand_supply_ai.strip(),
            news_summary.strip(),
            news_ai.strip(),
        ]):
            return "Нет данных для общего ИИ-анализа."

        if self.client is None:
            return self._build_global_fallback(
                demand_supply_summary,
                demand_supply_ai,
                news_summary,
                news_ai,
                "Не задан OPENAI_API_KEY",
            )

        prompt = self.build_global_futures_prompt(
            demand_supply_summary=demand_supply_summary,
            demand_supply_ai=demand_supply_ai,
            news_summary=news_summary,
            news_ai=news_ai,
        )

        try:
            response = self.client.responses.create(
                model="gpt-5.4",
                input=prompt,
            )
            text = response.output_text.strip()
            return text if text else "ИИ не вернул текстовый ответ."
        except Exception as e:
            return self._build_global_fallback(
                demand_supply_summary,
                demand_supply_ai,
                news_summary,
                news_ai,
                str(e),
            )

    def _format_news_for_prompt(self, news_list: list) -> str:
        lines = []

        for index, item in enumerate(news_list[:20], start=1):
            title = item.get("title", "Без заголовка")
            source = item.get("source", "Неизвестный источник")
            published_at = item.get("published_at", "")
            category = item.get("category", "")
            impact = item.get("impact", "neutral")
            importance = item.get("importance", 0)
            summary = item.get("summary", "")

            lines.append(
                f"{index}. "
                f"Заголовок: {title}\n"
                f"Источник: {source}\n"
                f"Время: {published_at}\n"
                f"Категория: {category}\n"
                f"Влияние: {impact}\n"
                f"Важность: {importance}\n"
                f"Описание: {summary}\n"
            )

        return "\n".join(lines)

    def _build_news_fallback(self, news_summary: str, news_items_text: str, error: str = "") -> str:
        result = [
            "ИИ-анализ новостей временно недоступен.",
            "",
            "Резервный локальный вывод:",
            news_summary if news_summary else "Сводка новостей отсутствует.",
            "",
            "Переданные новости:",
            news_items_text
        ]
        if error:
            result.extend(["", f"Ошибка: {error}"])
        return "\n".join(result)

    def _build_global_fallback(
        self,
        demand_supply_summary: str,
        demand_supply_ai: str,
        news_summary: str,
        news_ai: str,
        error: str = "",
    ) -> str:
        result = [
            "Общий ИИ-анализ BTC futures временно недоступен.",
            "",
            "Резервный локальный вывод:",
            "",
            "=== Спрос и предложение: summary ===",
            demand_supply_summary if demand_supply_summary else "Нет данных.",
            "",
            "=== Спрос и предложение: AI ===",
            demand_supply_ai if demand_supply_ai else "Нет данных.",
            "",
            "=== Новости: summary ===",
            news_summary if news_summary else "Нет данных.",
            "",
            "=== Новости: AI ===",
            news_ai if news_ai else "Нет данных.",
        ]
        if error:
            result.extend(["", f"Ошибка: {error}"])
        return "\n".join(result)

    def get_fallback_analysis(self, market_summary: str, error: str = "") -> str:
        result = [
            "ИИ-анализ временно недоступен.",
            "",
            "Резервный локальный вывод:",
            market_summary
        ]
        if error:
            result.extend(["", f"Ошибка: {error}"])
        return "\n".join(result)