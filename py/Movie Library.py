import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

JSON_FILE = "movies.json"

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library")
        self.root.geometry("800x500")

        # Данные
        self.movies = []          # полный список фильмов
        self.filtered_movies = [] # отфильтрованный список

        # Загрузка из JSON
        self.load_data()

        # Интерфейс
        self.create_input_frame()
        self.create_filter_frame()
        self.create_table()

        # Обновить таблицу
        self.refresh_table()

    # ---------------------- Работа с JSON ----------------------
    def load_data(self):
        if os.path.exists(JSON_FILE):
            try:
                with open(JSON_FILE, "r", encoding="utf-8") as f:
                    self.movies = json.load(f)
            except:
                self.movies = []
        else:
            self.movies = []

    def save_data(self):
        with open(JSON_FILE, "w", encoding="utf-8") as f:
            json.dump(self.movies, f, ensure_ascii=False, indent=4)

    # ---------------------- Валидация ----------------------
    def validate_input(self, title, genre, year_str, rating_str):
        if not title.strip():
            messagebox.showerror("Ошибка", "Название не может быть пустым")
            return False
        if not genre.strip():
            messagebox.showerror("Ошибка", "Жанр не может быть пустым")
            return False
        try:
            year = int(year_str)
            if year < 1888 or year > 2100:  # разумный диапазон
                messagebox.showerror("Ошибка", "Год должен быть от 1888 до 2100")
                return False
        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть целым числом")
            return False
        try:
            rating = float(rating_str)
            if rating < 0 or rating > 10:
                messagebox.showerror("Ошибка", "Рейтинг должен быть от 0 до 10")
                return False
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом")
            return False
        return True

    # ---------------------- Добавление фильма ----------------------
    def add_movie(self):
        title = self.entry_title.get()
        genre = self.entry_genre.get()
        year = self.entry_year.get()
        rating = self.entry_rating.get()

        if self.validate_input(title, genre, year, rating):
            movie = {
                "название": title.strip(),
                "жанр": genre.strip(),
                "год": int(year),
                "рейтинг": float(rating)
            }
            self.movies.append(movie)
            self.save_data()
            self.refresh_filters()      # обновить список жанров в фильтре
            self.apply_filter()         # переприменить фильтр
            # Очистить поля
            self.entry_title.delete(0, tk.END)
            self.entry_genre.delete(0, tk.END)
            self.entry_year.delete(0, tk.END)
            self.entry_rating.delete(0, tk.END)

    # ---------------------- Фильтрация ----------------------
    def refresh_filters(self):
        # Обновить выпадающий список жанров
        genres = sorted(set(m["жанр"] for m in self.movies))
        self.filter_genre_combo['values'] = ["Все"] + genres
        if self.filter_genre_var.get() not in genres and self.filter_genre_var.get() != "Все":
            self.filter_genre_var.set("Все")

    def apply_filter(self):
        genre = self.filter_genre_var.get()
        year_str = self.filter_year_entry.get()

        filtered = self.movies[:]

        # фильтр по жанру
        if genre != "Все":
            filtered = [m for m in filtered if m["жанр"] == genre]

        # фильтр по году
        if year_str.strip():
            try:
                year = int(year_str)
                filtered = [m for m in filtered if m["год"] == year]
            except:
                pass  # если не число, игнорируем фильтр по году

        self.filtered_movies = filtered
        self.refresh_table()

    def reset_filter(self):
        self.filter_genre_var.set("Все")
        self.filter_year_entry.delete(0, tk.END)
        self.apply_filter()

    # ---------------------- Таблица (Treeview) ----------------------
    def create_table(self):
        frame = ttk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ("название", "жанр", "год", "рейтинг")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings")
        self.tree.heading("название", text="Название")
        self.tree.heading("жанр", text="Жанр")
        self.tree.heading("год", text="Год")
        self.tree.heading("рейтинг", text="Рейтинг")
        self.tree.column("название", width=250)
        self.tree.column("жанр", width=150)
        self.tree.column("год", width=80)
        self.tree.column("рейтинг", width=80)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def refresh_table(self):
        # Очистить таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)
        # Заполнить отфильтрованными данными
        for movie in self.filtered_movies:
            self.tree.insert("", tk.END, values=(
                movie["название"], movie["жанр"], movie["год"], movie["рейтинг"]
            ))

    # ---------------------- Интерфейс ввода ----------------------
    def create_input_frame(self):
        frame = ttk.LabelFrame(self.root, text="Добавить фильм")
        frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(frame, text="Название:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.entry_title = ttk.Entry(frame, width=30)
        self.entry_title.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Жанр:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.entry_genre = ttk.Entry(frame, width=20)
        self.entry_genre.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(frame, text="Год:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.entry_year = ttk.Entry(frame, width=10)
        self.entry_year.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        ttk.Label(frame, text="Рейтинг (0-10):").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.entry_rating = ttk.Entry(frame, width=10)
        self.entry_rating.grid(row=1, column=3, padx=5, pady=5, sticky="w")

        btn_add = ttk.Button(frame, text="Добавить фильм", command=self.add_movie)
        btn_add.grid(row=1, column=4, padx=10, pady=5)

    # ---------------------- Интерфейс фильтрации ----------------------
    def create_filter_frame(self):
        frame = ttk.LabelFrame(self.root, text="Фильтрация")
        frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(frame, text="Жанр:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.filter_genre_var = tk.StringVar(value="Все")
        self.filter_genre_combo = ttk.Combobox(frame, textvariable=self.filter_genre_var, width=20)
        self.filter_genre_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Год выпуска:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.filter_year_entry = ttk.Entry(frame, width=10)
        self.filter_year_entry.grid(row=0, column=3, padx=5, pady=5)

        btn_apply = ttk.Button(frame, text="Применить фильтр", command=self.apply_filter)
        btn_apply.grid(row=0, column=4, padx=5, pady=5)
        btn_reset = ttk.Button(frame, text="Сбросить", command=self.reset_filter)
        btn_reset.grid(row=0, column=5, padx=5, pady=5)

        # Инициализация списка жанров
        self.refresh_filters()

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()