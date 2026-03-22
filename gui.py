import tkinter as tk
from tkinter import messagebox
from game import HangmanGame
import words
import utils

class HangmanGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Виселица")
        self.root.geometry("650x550")

        self.difficulty = "easy"  # easy, medium, hard
        self.category = "Фрукты"
        self.update_word_list()

        self.game = HangmanGame(self.current_words, max_wrong=self.get_max_wrong())
        self.setup_ui()
        self.update_display()

        # Загрузка темы
        self.current_theme = utils.load_theme()
        self.apply_theme(self.current_theme)

    def get_max_wrong(self):
        return {"easy": 8, "medium": 6, "hard": 4}[self.difficulty]

    def update_word_list(self):
        self.current_words = words.words_by_difficulty[self.difficulty].get(self.category, [])
        if not self.current_words:
            first_cat = list(words.words_by_difficulty[self.difficulty].keys())[0]
            self.category = first_cat
            self.current_words = words.words_by_difficulty[self.difficulty][first_cat]

    def setup_ui(self):
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=5, fill=tk.X)

        # Сложность
        tk.Label(top_frame, text="Сложность:").pack(side=tk.LEFT, padx=5)
        self.difficulty_var = tk.StringVar(value="Лёгкая")
        difficulty_menu = tk.OptionMenu(top_frame, self.difficulty_var, "Лёгкая", "Средняя", "Сложная", command=self.change_difficulty)
        difficulty_menu.pack(side=tk.LEFT, padx=5)

        # Категория
        tk.Label(top_frame, text="Категория:").pack(side=tk.LEFT, padx=5)
        self.category_var = tk.StringVar(value=self.category)
        self.category_menu = tk.OptionMenu(top_frame, self.category_var, *self.get_categories(), command=self.change_category)
        self.category_menu.pack(side=tk.LEFT, padx=5)

        # Кнопки
        self.stats_button = tk.Button(top_frame, text="Статистика", command=self.show_stats)
        self.stats_button.pack(side=tk.RIGHT, padx=5)

        self.export_button = tk.Button(top_frame, text="Экспорт", command=self.export_stats)
        self.export_button.pack(side=tk.RIGHT, padx=5)

        self.theme_button = tk.Button(top_frame, text="Тема", command=self.toggle_theme)
        self.theme_button.pack(side=tk.RIGHT, padx=5)

        # Игровое поле
        self.word_label = tk.Label(self.root, text="", font=("Courier", 28))
        self.word_label.pack(pady=20)

        self.gallows_label = tk.Label(self.root, text="", font=("Courier", 12), justify=tk.LEFT)
        self.gallows_label.pack(pady=10)

        self.attempts_label = tk.Label(self.root, text="")
        self.attempts_label.pack()

        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=10)

        self.letter_entry = tk.Entry(input_frame, width=5)
        self.letter_entry.pack(side=tk.LEFT, padx=5)
        self.letter_entry.bind("<Return>", lambda e: self.make_guess())

        self.guess_button = tk.Button(input_frame, text="Угадать", command=self.make_guess)
        self.guess_button.pack(side=tk.LEFT)

        self.hint_button = tk.Button(input_frame, text="Подсказка", command=self.give_hint)
        self.hint_button.pack(side=tk.LEFT, padx=5)

        self.used_label = tk.Label(self.root, text="")
        self.used_label.pack(pady=5)

        self.new_game_button = tk.Button(self.root, text="Новая игра", command=self.new_game)
        self.new_game_button.pack(pady=10)

    def get_categories(self):
        return list(words.words_by_difficulty[self.difficulty].keys())

    def change_difficulty(self, choice):
        mapping = {"Лёгкая": "easy", "Средняя": "medium", "Сложная": "hard"}
        self.difficulty = mapping[choice]
        self.update_word_list()
        self.category_var.set(self.category)
        # обновляем меню категорий
        menu = self.category_menu["menu"]
        menu.delete(0, "end")
        for cat in self.get_categories():
            menu.add_command(label=cat, command=lambda value=cat: self.category_var.set(value))
        self.game = HangmanGame(self.current_words, max_wrong=self.get_max_wrong())
        self.new_game()

    def change_category(self, category):
        self.category = category
        self.update_word_list()
        self.game = HangmanGame(self.current_words, max_wrong=self.get_max_wrong())
        self.new_game()

    def get_gallows_state(self):
        stages = [
            """
            ------
            |    |
            |
            |
            |
            |
            -
            """,
            """
            ------
            |    |
            |    O
            |
            |
            |
            -
            """,
            """
            ------
            |    |
            |    O
            |    |
            |
            |
            -
            """,
            """
            ------
            |    |
            |    O
            |   /|
            |
            |
            -
            """,
            """
            ------
            |    |
            |    O
            |   /|\\
            |
            |
            -
            """,
            """
            ------
            |    |
            |    O
            |   /|\\
            |   /
            |
            -
            """,
            """
            ------
            |    |
            |    O
            |   /|\\
            |   / \\
            |
            -
            """
        ]
        return stages[self.game.wrong_guesses]

    def update_display(self):
        self.word_label.config(text=self.game.get_display_word())
        self.attempts_label.config(text=f"Осталось попыток: {self.game.get_remaining_attempts()}")
        self.gallows_label.config(text=self.get_gallows_state())
        used = ' '.join(sorted(self.game.guessed_letters))
        self.used_label.config(text=f"Использованные буквы: {used}")

        if self.game.game_over:
            if self.game.won:
                utils.update_stats(True)
                messagebox.showinfo("Победа!", f"Вы угадали слово: {self.game.word}")
            else:
                utils.update_stats(False)
                messagebox.showinfo("Поражение", f"Вы проиграли. Загаданное слово: {self.game.word}")
            self.new_game()

    def make_guess(self):
        letter = self.letter_entry.get().strip()
        self.letter_entry.delete(0, tk.END)
        if not letter:
            return
        if len(letter) > 1:
            messagebox.showwarning("Ошибка", "Введите одну букву")
            return
        success, message = self.game.guess(letter)
        if not success:
            messagebox.showwarning("Информация", message)
        self.update_display()

    def give_hint(self):
        if self.game.game_over:
            messagebox.showinfo("Подсказка", "Игра уже окончена.")
            return
        hint_letter = self.game.hint()
        if hint_letter:
            self.game.guess(hint_letter)
            self.update_display()
            messagebox.showinfo("Подсказка", f"Подсказка: буква '{hint_letter}'")
        else:
            messagebox.showinfo("Подсказка", "Нет неотгаданных букв.")

    def new_game(self):
        self.game.reset()
        self.update_display()

    def show_stats(self):
        stats = utils.load_stats()
        text = (f"Сыграно игр: {stats['games_played']}\n"
                f"Побед: {stats['wins']}\n"
                f"Текущая серия: {stats['current_streak']}\n"
                f"Макс. серия: {stats['max_streak']}")
        messagebox.showinfo("Статистика", text)

    def export_stats(self):
        filename = utils.export_stats_to_txt()
        messagebox.showinfo("Экспорт", f"Статистика сохранена в файл\n{filename}")

    def toggle_theme(self):
        new_theme = "dark" if self.current_theme == "light" else "light"
        utils.save_theme(new_theme)
        self.current_theme = new_theme
        self.apply_theme(new_theme)

    def apply_theme(self, theme):
        if theme == "dark":
            bg = "#2e2e2e"
            fg = "#ffffff"
            entry_bg = "#3e3e3e"
            btn_bg = "#4e4e4e"
        else:
            bg = "#f0f0f0"
            fg = "#000000"
            entry_bg = "#ffffff"
            btn_bg = "#e0e0e0"

        self.root.configure(bg=bg)
        self.word_label.configure(bg=bg, fg=fg)
        self.gallows_label.configure(bg=bg, fg=fg)
        self.attempts_label.configure(bg=bg, fg=fg)
        self.used_label.configure(bg=bg, fg=fg)
        self.letter_entry.configure(bg=entry_bg, fg=fg, insertbackground=fg)
        for btn in [self.guess_button, self.hint_button, self.new_game_button,
                    self.stats_button, self.export_button, self.theme_button]:
            btn.configure(bg=btn_bg, fg=fg)