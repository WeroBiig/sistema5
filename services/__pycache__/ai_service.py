import os
from openai import OpenAI


class AIService:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    def build_prompt(self, market_summary: str) -> str:
        return f"""
Ты аналитик криптовалютного рынка.
Проанализируй сводку и дай краткий профессиональный вывод.

Требования к ответу:
1. Общая рыночная картина
2. Преобладание покупателей или продавцов
3. Есть ли признаки активности крупных игроков
4. Краткий вывод на ближайший момент
5. Без воды, только по данным

Рыночная сводка:
{market_summary}
""".strip()

    def get_ai_analysis(self, market_summary: str) -> str:
        prompt = self.build_prompt(market_summary)

        try:
            response = self.client.responses.create(
                model="gpt-5.4",
                input=prompt,
            )
            return response.output_text.strip()
        except Exception as e:
            return self.get_fallback_analysis(market_summary, str(e))

    def get_fallback_analysis(self, market_summary: str, error: str | None = None) -> str:
        base = (
            "ИИ-анализ временно недоступен. "
            "Используется резервный локальный режим.\n\n"
            f"Сводка:\n{market_summary}"
        )
        if error:
            base += f"\n\nТехническая ошибка: {error}"
        return base