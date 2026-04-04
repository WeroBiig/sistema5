import tkinter as tk
from tkinter import ttk

from services.market_data_service import MarketDataService
from services.ai_service import AIService


class DemandSupplyView(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=12)

        self.service = MarketDataService(whale_threshold_usdt=100000)
        self.ai_service = AIService()

        self.latest_market_data = None
        self.latest_summary_text = ""
        self.latest_ai_analysis_text = ""

        self.ai_window = None
        self.ai_text = None
        self.active_mousewheel_target = None

        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        self.market_var = tk.StringVar(value="Давление: нейтральное")
        self.buyers_var = tk.StringVar(value="Покупатели: —")
        self.sellers_var = tk.StringVar(value="Продавцы: —")
        self.result_var = tk.StringVar(value="Итог: —")

        self.build_ui()

    def build_ui(self):
        ttk.Label(
            self,
            text="Спрос и предложение",
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        top_frame = ttk.Frame(self)
        top_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        top_frame.columnconfigure(0, weight=1)
        top_frame.columnconfigure(1, weight=1)

        summary_frame = ttk.LabelFrame(top_frame, text="Краткий вывод", padding=10)
        summary_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        ttk.Label(
            summary_frame,
            text=(
                "Ниже показаны последние сделки, агрессивные сделки, объёмы "
                "и крупные сделки по Binance, HTX и Bybit."
            ),
            wraplength=420,
            justify="left"
        ).pack(anchor="w")

        status_frame = ttk.LabelFrame(top_frame, text="Текущее состояние", padding=10)
        status_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        ttk.Label(status_frame, textvariable=self.market_var).pack(anchor="w", pady=2)
        ttk.Label(status_frame, textvariable=self.buyers_var).pack(anchor="w", pady=2)
        ttk.Label(status_frame, textvariable=self.sellers_var).pack(anchor="w", pady=2)
        ttk.Label(status_frame, textvariable=self.result_var).pack(anchor="w", pady=2)

        buttons_frame = ttk.Frame(self)
        buttons_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        buttons_frame.columnconfigure(3, weight=1)

        ttk.Button(
            buttons_frame,
            text="Загрузить данные",
            command=self.load_market_data
        ).grid(row=0, column=0, padx=(0, 8), sticky="w")

        ttk.Button(
            buttons_frame,
            text="Анализ ИИ",
            command=self.show_ai_analysis_window
        ).grid(row=0, column=1, padx=(0, 8), sticky="w")

        ttk.Button(
            buttons_frame,
            text="Закрыть окно ИИ",
            command=self.close_ai_window
        ).grid(row=0, column=2, padx=(0, 8), sticky="w")

        self.info_label = ttk.Label(buttons_frame, text="", foreground="gray")
        self.info_label.grid(row=0, column=3, sticky="w")

        main_frame = ttk.Frame(self)
        main_frame.grid(row=3, column=0, sticky="nsew")
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)

        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=0, column=0, sticky="nsew")

        self.trades_tab = self._create_three_column_tab(notebook)
        self.aggressive_tab = self._create_three_column_tab(notebook)
        self.volume_tab = self._create_three_column_tab(notebook)
        self.whales_tab = self._create_three_column_tab(notebook)

        notebook.add(self.trades_tab["frame"], text="Последние сделки")
        notebook.add(self.aggressive_tab["frame"], text="Агрессивные сделки")
        notebook.add(self.volume_tab["frame"], text="Объёмы")
        notebook.add(self.whales_tab["frame"], text="Whales")

        self._set_text(self.trades_tab["binance"], "Нажмите «Загрузить данные»")
        self._set_text(self.trades_tab["htx"], "Нажмите «Загрузить данные»")
        self._set_text(self.trades_tab["bybit"], "Нажмите «Загрузить данные»")

        self._set_text(self.aggressive_tab["binance"], "Нажмите «Загрузить данные»")
        self._set_text(self.aggressive_tab["htx"], "Нажмите «Загрузить данные»")
        self._set_text(self.aggressive_tab["bybit"], "Нажмите «Загрузить данные»")

        self._set_text(self.volume_tab["binance"], "Нажмите «Загрузить данные»")
        self._set_text(self.volume_tab["htx"], "Нажмите «Загрузить данные»")
        self._set_text(self.volume_tab["bybit"], "Нажмите «Загрузить данные»")

        self._set_text(self.whales_tab["binance"], "Нажмите «Загрузить данные»")
        self._set_text(self.whales_tab["htx"], "Нажмите «Загрузить данные»")
        self._set_text(self.whales_tab["bybit"], "Нажмите «Загрузить данные»")

    def _create_three_column_tab(self, notebook):
        frame = ttk.Frame(notebook, padding=8)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)
        frame.columnconfigure(2, weight=1)
        frame.rowconfigure(1, weight=1)

        ttk.Label(frame, text="Binance", font=("Arial", 11, "bold")).grid(
            row=0, column=0, sticky="w", padx=(0, 6), pady=(0, 6)
        )
        ttk.Label(frame, text="HTX", font=("Arial", 11, "bold")).grid(
            row=0, column=1, sticky="w", padx=6, pady=(0, 6)
        )
        ttk.Label(frame, text="Bybit", font=("Arial", 11, "bold")).grid(
            row=0, column=2, sticky="w", padx=(6, 0), pady=(0, 6)
        )

        return {
            "frame": frame,
            "binance": self._create_text_box(frame, 1, 0, (0, 6)),
            "htx": self._create_text_box(frame, 1, 1, 6),
            "bybit": self._create_text_box(frame, 1, 2, (6, 0)),
        }

    def _create_text_box(self, parent, row, column, padx):
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=column, sticky="nsew", padx=padx)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        text = tk.Text(frame, wrap="word", font=("Consolas", 10))
        text.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        text.configure(yscrollcommand=scrollbar.set)

        text.bind("<Enter>", lambda event, widget=text: self._bind_mousewheel_to_widget(widget))
        text.bind("<Leave>", lambda event: self._unbind_mousewheel_if_needed())

        return text

    def _bind_mousewheel_to_widget(self, widget):
        self.active_mousewheel_target = widget
        root = self.winfo_toplevel()
        root.bind_all("<MouseWheel>", self._on_shared_mousewheel)

    def _unbind_mousewheel_if_needed(self):
        self.active_mousewheel_target = None
        root = self.winfo_toplevel()
        root.unbind_all("<MouseWheel>")

    def _on_shared_mousewheel(self, event):
        if self.active_mousewheel_target is None:
            return

        self.active_mousewheel_target.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )

    def _set_text(self, widget, content):
        widget.config(state="normal")
        widget.delete("1.0", tk.END)
        widget.insert("1.0", content)
        widget.config(state="disabled")

    def load_market_data(self):
        self.info_label.config(text="Загрузка...")
        self.update_idletasks()

        try:
            data = self.service.load_all()
            self.latest_market_data = data

            self._set_text(
                self.trades_tab["binance"],
                self.format_trades("Binance", data["binance"]["trades"])
            )
            self._set_text(
                self.trades_tab["htx"],
                self.format_trades("HTX", data["htx"]["trades"])
            )
            self._set_text(
                self.trades_tab["bybit"],
                self.format_trades("Bybit", data["bybit"]["trades"])
            )

            self._set_text(
                self.aggressive_tab["binance"],
                self.format_aggressive("Binance", data["binance"]["aggressive"])
            )
            self._set_text(
                self.aggressive_tab["htx"],
                self.format_aggressive("HTX", data["htx"]["aggressive"])
            )
            self._set_text(
                self.aggressive_tab["bybit"],
                self.format_aggressive("Bybit", data["bybit"]["aggressive"])
            )

            self._set_text(
                self.volume_tab["binance"],
                self.format_volume("Binance", data["binance"]["volume"])
            )
            self._set_text(
                self.volume_tab["htx"],
                self.format_volume("HTX", data["htx"]["volume"])
            )
            self._set_text(
                self.volume_tab["bybit"],
                self.format_volume("Bybit", data["bybit"]["volume"])
            )

            self._set_text(
                self.whales_tab["binance"],
                self.format_whales("Binance", data["binance"]["whales"])
            )
            self._set_text(
                self.whales_tab["htx"],
                self.format_whales("HTX", data["htx"]["whales"])
            )
            self._set_text(
                self.whales_tab["bybit"],
                self.format_whales("Bybit", data["bybit"]["whales"])
            )

            self.update_summary(data)
            self.latest_summary_text = self.build_market_summary(data)
            self.info_label.config(text="Готово")

        except Exception as exc:
            self.info_label.config(text=f"Ошибка: {exc}")

    def build_market_summary(self, data):
        total_buy_quote = (
            data["binance"]["aggressive"]["buy_quote"] +
            data["htx"]["aggressive"]["buy_quote"] +
            data["bybit"]["aggressive"]["buy_quote"]
        )
        total_sell_quote = (
            data["binance"]["aggressive"]["sell_quote"] +
            data["htx"]["aggressive"]["sell_quote"] +
            data["bybit"]["aggressive"]["sell_quote"]
        )

        total_buy_count = (
            data["binance"]["aggressive"]["buy_count"] +
            data["htx"]["aggressive"]["buy_count"] +
            data["bybit"]["aggressive"]["buy_count"]
        )
        total_sell_count = (
            data["binance"]["aggressive"]["sell_count"] +
            data["htx"]["aggressive"]["sell_count"] +
            data["bybit"]["aggressive"]["sell_count"]
        )

        whales_count = (
            len(data["binance"]["whales"]) +
            len(data["htx"]["whales"]) +
            len(data["bybit"]["whales"])
        )

        if total_buy_quote > total_sell_quote:
            pressure = "Преобладают агрессивные покупатели."
        elif total_buy_quote < total_sell_quote:
            pressure = "Преобладают агрессивные продавцы."
        else:
            pressure = "Давление примерно нейтральное."

        summary = f"""
Общая ситуация по BTC/USDT на Binance, HTX и Bybit.

Суммарный buy quote: {total_buy_quote:,.2f} USDT
Суммарный sell quote: {total_sell_quote:,.2f} USDT

Суммарный buy count: {total_buy_count}
Суммарный sell count: {total_sell_count}

Количество крупных сделок (whales): {whales_count}

Текущее давление:
{pressure}

Детализация по биржам:

Binance:
{self.format_aggressive("Binance", data["binance"]["aggressive"])}

Whales Binance:
{self.format_whales("Binance", data["binance"]["whales"])}

HTX:
{self.format_aggressive("HTX", data["htx"]["aggressive"])}

Whales HTX:
{self.format_whales("HTX", data["htx"]["whales"])}

Bybit:
{self.format_aggressive("Bybit", data["bybit"]["aggressive"])}

Whales Bybit:
{self.format_whales("Bybit", data["bybit"]["whales"])}
""".strip()

        return summary

    def show_ai_analysis_window(self):
        if not self.latest_market_data:
            self.info_label.config(text="Сначала загрузите данные")
            return

        try:
            self.info_label.config(text="ИИ анализирует...")
            self.update_idletasks()

            summary_text = self.build_market_summary(self.latest_market_data)
            self.latest_summary_text = summary_text

            ai_result = self.ai_service.get_analysis(summary_text)
            self.latest_ai_analysis_text = ai_result

            root = self.winfo_toplevel()
            root.update_idletasks()

            main_width = root.winfo_width()
            main_height = root.winfo_height()
            main_x = root.winfo_x()
            main_y = root.winfo_y()

            window_width = max(420, int(main_width * 0.5))
            window_height = max(260, int(main_height * 0.5))

            pos_x = main_x + int((main_width - window_width) / 2)
            pos_y = main_y + int((main_height - window_height) / 2)

            if self.ai_window is not None and self.ai_window.winfo_exists():
                self.ai_window.deiconify()
                self.ai_window.lift()
                self.ai_text.config(state="normal")
                self.ai_text.delete("1.0", tk.END)
                self.ai_text.insert("1.0", ai_result)
                self.ai_text.config(state="disabled")
                self.info_label.config(text="ИИ-анализ обновлён")
                return

            self.ai_window = tk.Toplevel(root)
            self.ai_window.title("Вывод ИИ")
            self.ai_window.geometry(f"{window_width}x{window_height}+{pos_x}+{pos_y}")
            self.ai_window.transient(root)

            self.ai_window.columnconfigure(0, weight=1)
            self.ai_window.rowconfigure(1, weight=1)

            title_label = ttk.Label(
                self.ai_window,
                text="Аналитическое заключение ИИ",
                font=("Arial", 12, "bold")
            )
            title_label.grid(row=0, column=0, sticky="w", padx=10, pady=(10, 6))

            text_frame = ttk.Frame(self.ai_window)
            text_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
            text_frame.columnconfigure(0, weight=1)
            text_frame.rowconfigure(0, weight=1)

            self.ai_text = tk.Text(text_frame, wrap="word", font=("Arial", 10))
            self.ai_text.grid(row=0, column=0, sticky="nsew")

            scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.ai_text.yview)
            scrollbar.grid(row=0, column=1, sticky="ns")
            self.ai_text.configure(yscrollcommand=scrollbar.set)

            self.ai_text.bind("<Enter>", lambda event: self._bind_mousewheel_to_widget(self.ai_text))
            self.ai_text.bind("<Leave>", lambda event: self._unbind_mousewheel_if_needed())

            self.ai_text.insert("1.0", ai_result)
            self.ai_text.config(state="disabled")

            self.info_label.config(text="ИИ-анализ готов")

        except Exception as exc:
            self.info_label.config(text=f"Ошибка ИИ: {exc}")

    def close_ai_window(self):
        if self.ai_window is not None and self.ai_window.winfo_exists():
            self.ai_window.destroy()
            self.ai_window = None
            self.ai_text = None

    def update_summary(self, data):
        total_buy_quote = (
            data["binance"]["aggressive"]["buy_quote"] +
            data["htx"]["aggressive"]["buy_quote"] +
            data["bybit"]["aggressive"]["buy_quote"]
        )
        total_sell_quote = (
            data["binance"]["aggressive"]["sell_quote"] +
            data["htx"]["aggressive"]["sell_quote"] +
            data["bybit"]["aggressive"]["sell_quote"]
        )

        whales_count = (
            len(data["binance"]["whales"]) +
            len(data["htx"]["whales"]) +
            len(data["bybit"]["whales"])
        )

        if total_buy_quote > total_sell_quote:
            pressure = "покупательское"
            result = "агрессивные покупатели сильнее"
        elif total_buy_quote < total_sell_quote:
            pressure = "продавцов"
            result = "агрессивные продавцы сильнее"
        else:
            pressure = "нейтральное"
            result = "баланс примерно равный"

        self.market_var.set(f"Давление: {pressure}")
        self.buyers_var.set(f"Покупатели: {total_buy_quote:,.2f} USDT")
        self.sellers_var.set(f"Продавцы: {total_sell_quote:,.2f} USDT")
        self.result_var.set(f"Итог: {result}; whales обнаружено: {whales_count}")

    def format_trades(self, exchange_name, trades):
        lines = [exchange_name, ""]
        lines.append("Сторона | Цена | Кол-во | Объём USDT")
        lines.append("-" * 44)

        for trade in trades[:15]:
            lines.append(
                f"{trade['side']:<7} | "
                f"{trade['price']:>10,.2f} | "
                f"{trade['qty']:>10,.6f} | "
                f"{trade['quote_qty']:>12,.2f}"
            )

        return "\n".join(lines)

    def format_aggressive(self, exchange_name, aggressive):
        lines = [exchange_name, ""]
        lines.append(f"Buy count:  {aggressive['buy_count']}")
        lines.append(f"Sell count: {aggressive['sell_count']}")
        lines.append("")
        lines.append(f"Buy quote:  {aggressive['buy_quote']:,.2f} USDT")
        lines.append(f"Sell quote: {aggressive['sell_quote']:,.2f} USDT")

        if aggressive["buy_quote"] > aggressive["sell_quote"]:
            lines.append("")
            lines.append("Вывод: преобладают агрессивные покупки")
        elif aggressive["buy_quote"] < aggressive["sell_quote"]:
            lines.append("")
            lines.append("Вывод: преобладают агрессивные продажи")
        else:
            lines.append("")
            lines.append("Вывод: нейтрально")

        return "\n".join(lines)

    def format_volume(self, exchange_name, volume):
        lines = [exchange_name, ""]
        lines.append("5 свечей по 1 минуте")
        lines.append("")
        lines.append(f"Base volume:  {volume['total_base_volume']:,.6f} BTC")
        lines.append(f"Quote volume: {volume['total_quote_volume']:,.2f} USDT")
        lines.append("")
        lines.append("По свечам:")

        for candle in volume["candles"]:
            lines.append(
                f"- BTC: {candle['base_volume']:,.6f} | "
                f"USDT: {candle['quote_volume']:,.2f}"
            )

        return "\n".join(lines)

    def format_whales(self, exchange_name, whales):
        lines = [exchange_name, ""]
        lines.append("Порог whale: 100,000 USDT")
        lines.append("")

        if not whales:
            lines.append("Крупные сделки не обнаружены")
            return "\n".join(lines)

        for trade in whales:
            lines.append(
                f"{trade['side']:<7} | "
                f"{trade['price']:>10,.2f} | "
                f"{trade['qty']:>10,.6f} | "
                f"{trade['quote_qty']:>12,.2f}"
            )

        return "\n".join(lines)

    def get_summary_for_ai(self) -> str:
        return self.latest_summary_text.strip()

    def get_ai_analysis_text(self) -> str:
        return self.latest_ai_analysis_text.strip()