from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser

from services.ai_service import AIService
from services.news_service import NewsService
from services.news_analysis_service import NewsAnalysisService


class NewsView(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        self.ai_service = AIService()
        self.news_service = NewsService()
        self.analysis_service = NewsAnalysisService()

        self.news_data = []
        self.latest_summary_text = ""
        self.latest_ai_analysis_text = ""

        self.filter_var = tk.StringVar(value="all")
        self.only_important_var = tk.BooleanVar(value=False)

        self._build_ui()
        self.refresh_news()

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        top_frame = ttk.Frame(self, padding=(0, 0, 0, 8))
        top_frame.grid(row=0, column=0, sticky="ew")
        top_frame.columnconfigure(20, weight=1)

        ttk.Label(
            top_frame,
            text="Новости и информационный фон",
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, padx=(0, 10), sticky="w")

        ttk.Button(
            top_frame,
            text="Обновить",
            command=self.refresh_news
        ).grid(row=0, column=1, padx=(0, 10), sticky="w")

        ttk.Button(
            top_frame,
            text="Анализ ИИ",
            command=self.open_ai_analysis_window
        ).grid(row=0, column=2, padx=(0, 15), sticky="w")

        ttk.Label(top_frame, text="Влияние:").grid(
            row=0, column=3, padx=(0, 5), sticky="w"
        )

        filter_combo = ttk.Combobox(
            top_frame,
            textvariable=self.filter_var,
            values=["all", "bullish", "bearish", "neutral"],
            state="readonly",
            width=12,
        )
        filter_combo.grid(row=0, column=4, padx=(0, 10), sticky="w")
        filter_combo.bind("<<ComboboxSelected>>", lambda event: self.render_news())

        ttk.Checkbutton(
            top_frame,
            text="Только важные",
            variable=self.only_important_var,
            command=self.render_news,
        ).grid(row=0, column=5, padx=(0, 10), sticky="w")

        ttk.Button(
            top_frame,
            text="Открыть ссылку",
            command=self.open_selected_link
        ).grid(row=0, column=6, sticky="w")

        main_frame = ttk.Frame(self)
        main_frame.grid(row=1, column=0, sticky="nsew")
        main_frame.columnconfigure(0, weight=3)
        main_frame.columnconfigure(1, weight=2)
        main_frame.rowconfigure(0, weight=1)

        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(0, weight=1)

        columns = ("time", "source", "category", "impact", "importance", "title")
        self.tree = ttk.Treeview(left_frame, columns=columns, show="headings")
        self.tree.grid(row=0, column=0, sticky="nsew")

        self.tree.heading("time", text="Время")
        self.tree.heading("source", text="Источник")
        self.tree.heading("category", text="Категория")
        self.tree.heading("impact", text="Влияние")
        self.tree.heading("importance", text="Важность")
        self.tree.heading("title", text="Заголовок")

        self.tree.column("time", width=140, anchor="center")
        self.tree.column("source", width=120, anchor="center")
        self.tree.column("category", width=110, anchor="center")
        self.tree.column("impact", width=90, anchor="center")
        self.tree.column("importance", width=80, anchor="center")
        self.tree.column("title", width=500, anchor="w")

        tree_scroll_y = ttk.Scrollbar(left_frame, orient="vertical", command=self.tree.yview)
        tree_scroll_y.grid(row=0, column=1, sticky="ns")

        tree_scroll_x = ttk.Scrollbar(left_frame, orient="horizontal", command=self.tree.xview)
        tree_scroll_x.grid(row=1, column=0, sticky="ew")

        self.tree.configure(
            yscrollcommand=tree_scroll_y.set,
            xscrollcommand=tree_scroll_x.set
        )

        self.tree.bind("<<TreeviewSelect>>", self.on_select_news)
        self.tree.bind("<Double-1>", lambda event: self.open_selected_link())

        right_frame = ttk.Frame(main_frame)
        right_frame.grid(row=0, column=1, sticky="nsew")
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=1)
        right_frame.rowconfigure(3, weight=2)

        ttk.Label(
            right_frame,
            text="Сводка",
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))

        summary_frame = ttk.Frame(right_frame)
        summary_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        summary_frame.columnconfigure(0, weight=1)
        summary_frame.rowconfigure(0, weight=1)

        self.summary_text = tk.Text(summary_frame, wrap="word", height=8)
        self.summary_text.grid(row=0, column=0, sticky="nsew")

        summary_scroll = ttk.Scrollbar(
            summary_frame,
            orient="vertical",
            command=self.summary_text.yview
        )
        summary_scroll.grid(row=0, column=1, sticky="ns")
        self.summary_text.configure(yscrollcommand=summary_scroll.set)

        ttk.Label(
            right_frame,
            text="Детали новости",
            font=("Arial", 12, "bold")
        ).grid(row=2, column=0, sticky="w", pady=(0, 5))

        details_frame = ttk.Frame(right_frame)
        details_frame.grid(row=3, column=0, sticky="nsew")
        details_frame.columnconfigure(0, weight=1)
        details_frame.rowconfigure(0, weight=1)

        self.details_text = tk.Text(details_frame, wrap="word")
        self.details_text.grid(row=0, column=0, sticky="nsew")

        details_scroll = ttk.Scrollbar(
            details_frame,
            orient="vertical",
            command=self.details_text.yview
        )
        details_scroll.grid(row=0, column=1, sticky="ns")
        self.details_text.configure(yscrollcommand=details_scroll.set)

        self.summary_text.bind("<MouseWheel>", self._on_summary_mousewheel)
        self.details_text.bind("<MouseWheel>", self._on_details_mousewheel)

    def refresh_news(self):
        try:
            news = self.news_service.get_news(limit=40)
            self.news_data = self.analysis_service.analyze_news_list(news)
            self.render_news()

            summary = self.analysis_service.build_summary(self.news_data)
            self.latest_summary_text = summary

            self.summary_text.delete("1.0", tk.END)
            self.summary_text.insert(tk.END, summary)

        except Exception as exc:
            messagebox.showerror("Ошибка", f"Не удалось загрузить новости:\n{exc}")

    def render_news(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        current_filter = self.filter_var.get()
        only_important = self.only_important_var.get()

        for index, item in enumerate(self.news_data):
            if current_filter != "all" and item.get("impact") != current_filter:
                continue

            if only_important and item.get("importance", 0) < 8:
                continue

            self.tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    item.get("published_at", ""),
                    item.get("source", ""),
                    item.get("category", ""),
                    item.get("impact", ""),
                    item.get("importance", ""),
                    item.get("title", ""),
                )
            )

    def on_select_news(self, event=None):
        selection = self.tree.selection()
        if not selection:
            return

        item_index = int(selection[0])
        if item_index >= len(self.news_data):
            return

        item = self.news_data[item_index]

        details = (
            f"Заголовок: {item.get('title', '')}\n\n"
            f"Источник: {item.get('source', '')}\n"
            f"Время: {item.get('published_at', '')}\n"
            f"Категория: {item.get('category', '')}\n"
            f"Влияние: {item.get('impact', '')}\n"
            f"Важность: {item.get('importance', '')}\n\n"
            f"Описание:\n{item.get('summary', '')}\n\n"
            f"Ссылка:\n{item.get('url', '')}"
        )

        self.details_text.delete("1.0", tk.END)
        self.details_text.insert(tk.END, details)

    def open_selected_link(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Информация", "Сначала выбери новость.")
            return

        item_index = int(selection[0])
        if item_index >= len(self.news_data):
            return

        url = self.news_data[item_index].get("url", "").strip()
        if not url:
            messagebox.showinfo("Информация", "У выбранной новости нет ссылки.")
            return

        webbrowser.open(url)

    def open_ai_analysis_window(self):
        if not self.news_data:
            messagebox.showinfo("Информация", "Нет новостей для ИИ-анализа.")
            return

        news_summary = self.get_summary_for_ai()
        ai_result = self.ai_service.get_news_analysis(self.news_data, news_summary)
        self.latest_ai_analysis_text = ai_result

        ai_window = tk.Toplevel(self)
        ai_window.title("ИИ-анализ новостей")
        ai_window.geometry("720x520")

        container = ttk.Frame(ai_window, padding=10)
        container.pack(fill="both", expand=True)

        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        ai_text = tk.Text(container, wrap="word", font=("Arial", 11))
        ai_text.grid(row=0, column=0, sticky="nsew")

        ai_scroll = ttk.Scrollbar(container, orient="vertical", command=ai_text.yview)
        ai_scroll.grid(row=0, column=1, sticky="ns")

        ai_text.configure(yscrollcommand=ai_scroll.set)
        ai_text.insert("1.0", ai_result)
        ai_text.configure(state="disabled")

        ai_text.bind("<MouseWheel>", lambda event: self._scroll_text_widget(ai_text, event))

    def get_summary_for_ai(self) -> str:
        if self.latest_summary_text.strip():
            return self.latest_summary_text.strip()

        text = self.summary_text.get("1.0", tk.END).strip()
        return text if text else ""

    def get_ai_analysis_text(self) -> str:
        return self.latest_ai_analysis_text.strip()

    def _scroll_text_widget(self, widget, event):
        widget.yview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"

    def _on_summary_mousewheel(self, event):
        self.summary_text.yview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"

    def _on_details_mousewheel(self, event):
        self.details_text.yview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"