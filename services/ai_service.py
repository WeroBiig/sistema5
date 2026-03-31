class AIService:
    def build_market_summary(self, market_data):
        lines = []
        lines.append("BTC/USDT")
        lines.append("")

        for exchange_key in ["binance", "htx", "bybit"]:
            exchange_data = market_data.get(exchange_key, {})
            exchange_name = exchange_data.get("exchange", exchange_key)

            aggressive = exchange_data.get("aggressive", {})
            volume = exchange_data.get("volume", {})
            whales = exchange_data.get("whales", [])

            lines.append(f"{exchange_name}:")
            lines.append(f"- buy quote: {aggressive.get('buy_quote', 0):,.2f} USDT")
            lines.append(f"- sell quote: {aggressive.get('sell_quote', 0):,.2f} USDT")
            lines.append(f"- 5m quote volume: {volume.get('total_quote_volume', 0):,.2f} USDT")
            lines.append(f"- whales count: {len(whales)}")
            lines.append("")

        lines.append("Сделай вывод по рынку:")
        lines.append("1. Кто сильнее — покупатели или продавцы")
        lines.append("2. Подтверждается ли движение объёмом")
        lines.append("3. Есть ли крупные сделки")
        lines.append("4. Какой предварительный вывод по BTC/USDT")

        return "\n".join(lines)

    def analyze_market_data(self, market_data):
        summary_text = self.build_market_summary(market_data)

        total_buy = 0.0
        total_sell = 0.0
        total_volume = 0.0
        whales_count = 0

        for exchange_key in ["binance", "htx", "bybit"]:
            exchange_data = market_data.get(exchange_key, {})
            aggressive = exchange_data.get("aggressive", {})
            volume = exchange_data.get("volume", {})
            whales = exchange_data.get("whales", [])

            total_buy += aggressive.get("buy_quote", 0.0)
            total_sell += aggressive.get("sell_quote", 0.0)
            total_volume += volume.get("total_quote_volume", 0.0)
            whales_count += len(whales)

        if total_buy > total_sell:
            pressure = "Покупатели сейчас выглядят сильнее продавцов."
        elif total_buy < total_sell:
            pressure = "Продавцы сейчас выглядят сильнее покупателей."
        else:
            pressure = "Баланс покупателей и продавцов близок к нейтральному."

        if total_volume > 0:
            volume_comment = f"Суммарный объём по трём биржам: {total_volume:,.2f} USDT."
        else:
            volume_comment = "Объём пока не определён."

        whales_comment = f"Количество крупных сделок: {whales_count}."

        if total_buy > total_sell and whales_count > 0:
            final_conclusion = (
                "Предварительный вывод: рынок получает поддержку со стороны спроса, "
                "но решение нужно подтверждать следующими обновлениями."
            )
        elif total_buy < total_sell:
            final_conclusion = (
                "Предварительный вывод: давление продавцов выше, "
                "поэтому риск снижения остаётся повышенным."
            )
        else:
            final_conclusion = (
                "Предварительный вывод: рынок пока без явного преимущества одной стороны."
            )

        result_lines = [
            "Вывод ИИ",
            "",
            "Сводка, отправляемая в ИИ:",
            summary_text,
            "",
            "Аналитическое заключение:",
            f"1. Давление рынка: {pressure}",
            f"2. Объём: {volume_comment}",
            f"3. Крупные сделки: {whales_comment}",
            f"4. Итог: {final_conclusion}",
        ]

        return "\n".join(result_lines)