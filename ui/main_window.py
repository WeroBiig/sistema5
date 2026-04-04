import tkinter as tk
from tkinter import ttk, messagebox
import requests

from modules.demand_supply_view import DemandSupplyView
from modules.news_view import NewsView
from services.global_analysis_service import GlobalAnalysisService

BINANCE_PRICE_URL = "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
UPDATE_INTERVAL_MS = 5000
REQUEST_TIMEOUT = 10
MAX_POINTS = 20


class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("BTC/USDT — Binance")
        self.root.geometry("1380x900")

        self.update_job = None
        self.price_history = []

        self.price_var = tk.StringVar(value="Загрузка...")

        self.factor_buttons = [
            "Спрос и предложение",
            "Новости и информационный фон",
            "Регулирование и политика государств",
            "Доверие и ожидания инвесторов",
            "Технологии и развитие проекта",
            "Крупные игроки",
            "Конкуренция и рынок в целом",
            "Халвинг",
            "Ликвидность",
            "Макроэкономика",
            "Технический анализ",
        ]

        self.current_view = None
        self.demand_supply_view = None
        self.news_view = None
        self.global_analysis_service = GlobalAnalysisService()

        self.build_ui()
        self.update_price()
        self.select_factor("Спрос и предложение")

    def run(self):
        self.root.mainloop()

    def build_ui(self):
        self.root.columnconfigure(0, weight=0)
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        left_panel = ttk.Frame(self.root, padding=10)
        left_panel.grid(row=0, column=0, sticky="nsew")

        right_panel = ttk.Frame(self.root, padding=10)
        right_panel.grid(row=0, column=1, sticky="nsew")

        self.build_left(left_panel)
        self.build_right(right_panel)

    def build_left(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(5, weight=1)

        ttk.Label(parent, text="Bitcoin", font=("Arial", 12, "bold")).grid(
            row=0, column=0, pady=(0, 2), sticky="ew"
        )

        ttk.Label(parent, text="BTC/USDT").grid(
            row=1, column=0, pady=(0, 5), sticky="ew"
        )

        self.price_label = ttk.Label(parent, textvariable=self.price_var, font=("Arial", 18))
        self.price_label.grid(row=2, column=0, pady=(0, 10), sticky="ew")

        self.chart_canvas = tk.Canvas(parent, width=300, height=150, bg="white")
        self.chart_canvas.grid(row=3, column=0, pady=(0, 10), sticky="ew")

        ttk.Button(
            parent,
            text="Анализ ИИ",
            command=self.open_global_ai_analysis_window
        ).grid(row=4, column=0, pady=(0, 10), sticky="ew")

        buttons_block = ttk.Frame(parent)
        buttons_block.grid(row=5, column=0, sticky="nsew")

        buttons_block.columnconfigure(0, weight=1)
        buttons_block.rowconfigure(0, weight=1)

        canvas = tk.Canvas(buttons_block, highlightthickness=0)
        scrollbar = ttk.Scrollbar(buttons_block, orient="vertical", command=canvas.yview)

        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        canvas.configure(yscrollcommand=scrollbar.set)

        scroll_frame = ttk.Frame(canvas)
        canvas_window = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

        def update_scrollregion(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def resize_inner_frame(event):
            canvas.itemconfigure(canvas_window, width=event.width)

        scroll_frame.bind("<Configure>", update_scrollregion)
        canvas.bind("<Configure>", resize_inner_frame)

        for name in self.factor_buttons:
            ttk.Button(
                scroll_frame,
                text=name,
                command=lambda n=name: self.select_factor(n)
            ).pack(fill="x", pady=2, padx=2)

        self.left_scroll_canvas = canvas
        self.root.bind_all("<MouseWheel>", self.on_mousewheel)

    def build_right(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)

        self.content_frame = ttk.Frame(parent)
        self.content_frame.grid(row=0, column=0, sticky="nsew")

        self.content_frame.columnconfigure(0, weight=1)
        self.content_frame.rowconfigure(0, weight=1)

    def on_mousewheel(self, event):
        if hasattr(self, "left_scroll_canvas"):
            self.left_scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def clear_content_frame(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def select_factor(self, name):
        self.clear_content_frame()

        if name == "Спрос и предложение":
            self.demand_supply_view = DemandSupplyView(self.content_frame)
            self.current_view = self.demand_supply_view
            self.current_view.grid(row=0, column=0, sticky="nsew")

        elif name == "Новости и информационный фон":
            self.news_view = NewsView(self.content_frame)
            self.current_view = self.news_view
            self.current_view.grid(row=0, column=0, sticky="nsew")

        else:
            placeholder = ttk.Frame(self.content_frame, padding=12)
            placeholder.grid(row=0, column=0, sticky="nsew")
            placeholder.columnconfigure(0, weight=1)

            ttk.Label(
                placeholder,
                text=name,
                font=("Arial", 16, "bold")
            ).grid(row=0, column=0, sticky="w", pady=(0, 10))

            ttk.Label(
                placeholder,
                text="Этот модуль будет реализован следующим шагом.",
                font=("Arial", 11)
            ).grid(row=1, column=0, sticky="w")

    def get_btc_price(self):
        response = requests.get(BINANCE_PRICE_URL, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return float(response.json()["price"])

    def update_price(self):
        try:
            price = self.get_btc_price()
            self.price_var.set(f"{price:.2f} USDT")

            self.price_history.append(price)
            if len(self.price_history) > MAX_POINTS:
                self.price_history.pop(0)

            self.draw_chart()

        except Exception:
            pass

        self.update_job = self.root.after(UPDATE_INTERVAL_MS, self.update_price)

    def draw_chart(self):
        self.chart_canvas.delete("all")

        if len(self.price_history) < 2:
            return

        w, h = 300, 150
        min_p = min(self.price_history)
        max_p = max(self.price_history)

        step = w / (len(self.price_history) - 1)

        points = []
        for i, p in enumerate(self.price_history):
            x = i * step
            y = h - ((p - min_p) / (max_p - min_p + 0.0001)) * h
            points += [x, y]

        self.chart_canvas.create_line(points)

    def open_global_ai_analysis_window(self):
        demand_supply_summary = self._safe_get_text(
            self.demand_supply_view,
            "get_summary_for_ai"
        )
        demand_supply_ai = self._safe_get_text(
            self.demand_supply_view,
            "get_ai_analysis_text"
        )
        news_summary = self._safe_get_text(
            self.news_view,
            "get_summary_for_ai"
        )
        news_ai = self._safe_get_text(
            self.news_view,
            "get_ai_analysis_text"
        )

        if not any([demand_supply_summary, demand_supply_ai, news_summary, news_ai]):
            messagebox.showinfo(
                "Информация",
                "Нет данных для общего ИИ-анализа.\n"
                "Открой модули и сформируй в них данные."
            )
            return

        result = self.global_analysis_service.build_global_analysis(
            demand_supply_summary=demand_supply_summary,
            demand_supply_ai=demand_supply_ai,
            news_summary=news_summary,
            news_ai=news_ai,
        )

        self._show_global_analysis_window(result)

    def _show_global_analysis_window(self, analysis_text: str):
        window = tk.Toplevel(self.root)
        window.title("Общий ИИ-анализ BTC Futures")
        window.geometry("820x620")

        container = ttk.Frame(window, padding=10)
        container.pack(fill="both", expand=True)

        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        text_widget = tk.Text(container, wrap="word", font=("Arial", 11))
        text_widget.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(container, orient="vertical", command=text_widget.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")

        text_widget.configure(yscrollcommand=scrollbar.set)
        text_widget.insert("1.0", analysis_text)
        text_widget.configure(state="disabled")

        text_widget.bind(
            "<MouseWheel>",
            lambda event: self._scroll_text_widget(text_widget, event)
        )

    def _scroll_text_widget(self, widget, event):
        widget.yview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"

    def _safe_get_text(self, view_obj, method_name: str) -> str:
        if view_obj is None:
            return ""

        method = getattr(view_obj, method_name, None)
        if callable(method):
            try:
                value = method()
                return value.strip() if isinstance(value, str) else ""
            except Exception:
                return ""

        return ""

    def stop(self):
        if self.update_job is not None:
            self.root.after_cancel(self.update_job)
            self.update_job = None


def main():
    app = MainWindow()
    app.run()


if __name__ == "__main__":
    main()