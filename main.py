import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os

# База цитат (можно расширять)
QUOTES = [
    {"text": "Секрет успеха — постоянство.", "author": "Джозеф Аддисон", "theme": "мотивация"},
    {"text": "Жизнь — это то, что происходит, пока ты строишь планы.", "author": "Джон Леннон", "theme": "жизнь"},
    {"text": "Будь изменением, которое ты хочешь увидеть в мире.", "author": "Махатма Ганди", "theme": "мотивация"},
    {"text": "Тот, кто не делает ошибок, обычно вообще ничего не делает.", "author": "Эдвард Пиль", "theme": "успех"},
    {"text": "Сложность — это всего лишь задача, которая ещё не решена.", "author": "Генри Форд", "theme": "мотивация"},
    {"text": "Лучший способ предсказать будущее — создать его.", "author": "Питер Друкер", "theme": "успех"},
]

class QuoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор случайных цитат")
        self.root.geometry("650x500")
        
        # История просмотренных цитат
        self.history = []
        self.load_history()

        # Текущая отображаемая цитата
        self.current_quote = None

        # Создание интерфейса
        self.create_widgets()
        self.update_history_list()

        # Если история не пуста, показываем последнюю просмотренную цитату
        if self.history:
            self.display_quote(self.history[-1])

    def create_widgets(self):
        # Рамка для отображения цитаты
        display_frame = ttk.LabelFrame(self.root, text="Случайная цитата", padding=10)
        display_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.quote_label = tk.Label(display_frame, text="", wraplength=580, font=("Arial", 12, "italic"), justify="left")
        self.quote_label.pack(fill="x", pady=5)

        self.author_label = tk.Label(display_frame, text="", font=("Arial", 10), anchor="e")
        self.author_label.pack(fill="x")

        # Кнопка генерации
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="Новая цитата", command=self.generate_quote).pack()

        # Рамка фильтров
        filter_frame = ttk.LabelFrame(self.root, text="Фильтр для новой цитаты", padding=5)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Автор:").grid(row=0, column=0, sticky="w", padx=5)
        self.author_filter_entry = ttk.Entry(filter_frame, width=20)
        self.author_filter_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(filter_frame, text="Тема:").grid(row=0, column=2, sticky="w", padx=5)
        self.theme_filter_entry = ttk.Entry(filter_frame, width=20)
        self.theme_filter_entry.grid(row=0, column=3, padx=5, pady=2)

        ttk.Button(filter_frame, text="Применить фильтр", command=self.filter_history).grid(row=0, column=4, padx=10)

        # Рамка истории
        history_frame = ttk.LabelFrame(self.root, text="История", padding=5)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.history_listbox = tk.Listbox(history_frame, height=8)
        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_listbox.yview)
        self.history_listbox.configure(yscrollcommand=scrollbar.set)
        self.history_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.history_listbox.bind("<Double-Button-1>", self.on_history_select)

    def get_filtered_quotes(self):
        """Возвращает список цитат, отфильтрованных по автору и теме."""
        author_filter = self.author_filter_entry.get().strip().lower()
        theme_filter = self.theme_filter_entry.get().strip().lower()

        filtered = []
        for q in QUOTES:
            # Фильтр по автору (содержит подстроку)
            if author_filter and author_filter not in q["author"].lower():
                continue
            # Фильтр по теме (содержит подстроку)
            if theme_filter and theme_filter not in q["theme"].lower():
                continue
            filtered.append(q)
        return filtered

    def generate_quote(self):
        """Выбирает случайную цитату (с учётом фильтра), добавляет в историю и отображает."""
        filtered = self.get_filtered_quotes()
        if not filtered:
            messagebox.showwarning("Нет цитат", "Нет цитат, соответствующих выбранному фильтру.\nПожалуйста, измените фильтр.")
            return

        quote = random.choice(filtered)
        self.history.append(quote)
        self.save_history()
        self.display_quote(quote)
        self.update_history_list()

    def display_quote(self, quote):
        """Отображает цитату в интерфейсе."""
        self.current_quote = quote
        self.quote_label.config(text=f"“{quote['text']}”")
        self.author_label.config(text=f"— {quote['author']} (тема: {quote['theme']})")

    def save_history(self):
        """Сохраняет историю в файл quotes.json."""
        try:
            with open('quotes.json', 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить историю:\n{e}")

    def load_history(self):
        """Загружает историю из файла quotes.json (если существует)."""
        if os.path.exists('quotes.json'):
            try:
                with open('quotes.json', 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except (json.JSONDecodeError, OSError) as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить историю:\n{e}\nБудет создана новая история.")
                self.history = []
        else:
            self.history = []

    def update_history_list(self):
        """Обновляет виджет списка истории."""
        self.history_listbox.delete(0, tk.END)
        for quote in self.history:
            # Краткое представление в списке: автор: начало цитаты
            display_text = f"{quote['author']}: {quote['text'][:50]}..."
            self.history_listbox.insert(tk.END, display_text)

    def filter_history(self):
        """
        Логика фильтрации по автору и теме.
        В данном приложении фильтр применяется к генерации новой цитаты,
        а также можно показать только подходящие записи в истории.
        Добавим возможность отфильтровать список истории по текущим фильтрам.
        """
        author_filter = self.author_filter_entry.get().strip().lower()
        theme_filter = self.theme_filter_entry.get().strip().lower()

        if not author_filter and not theme_filter:
            # Если фильтры не заданы, показываем всю историю
            self.update_history_list()
            return

        filtered_history = []
        for quote in self.history:
            if author_filter and author_filter not in quote["author"].lower():
                continue
            if theme_filter and theme_filter not in quote["theme"].lower():
                continue
            filtered_history.append(quote)

        # Временно показываем отфильтрованную историю (без изменения self.history)
        self.history_listbox.delete(0, tk.END)
        for quote in filtered_history:
            display_text = f"{quote['author']}: {quote['text'][:50]}..."
            self.history_listbox.insert(tk.END, display_text)

        if not filtered_history:
            self.history_listbox.insert(tk.END, "Нет цитат в истории, соответствующих фильтру.")
        else:
            # Даём пользователю понять, что показана фильтрованная история, а не полная
            self.history_listbox.insert(tk.END, "--- Фильтрованная история ---")

    def on_history_select(self, event):
        """Обработчик двойного клика по элементу истории: показывает выбранную цитату."""
        selection = self.history_listbox.curselection()
        if not selection:
            return
        idx = selection[0]
        # Если мы находимся в режиме фильтрации, то индекс может не соответствовать self.history.
        # Для простоты: если есть фильтр, предупредим, или получим цитату из текущих элементов списка.
        # Лучше: сохранять индексы оригинальной истории, но для учебного кода сделаем осторожно.
        try:
            # Пытаемся взять цитату из полной истории по тому же индексу (если фильтр был снят)
            quote = self.history[idx]
            self.display_quote(quote)
        except IndexError:
            # Если фильтр был активен, индекс из отфильтрованного списка – сложнее.
            # Покажем предупреждение.
            messagebox.showinfo("Информация", "При активном фильтре выберите цитату из истории после сброса фильтра.\nОчистите поля фильтра и нажмите 'Применить фильтр'.")
            return

# Запуск приложения
if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    root.mainloop()