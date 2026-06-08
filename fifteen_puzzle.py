import tkinter as tk
from tkinter import messagebox
import random
import time
import json
import os
import threading

class FifteenPuzzle:

    def __init__(self, root):
        """
        Инициализация игры: создание окна, загрузка рекордов, настройка интерфейса.
        """
        self.root = root
        self.root.title("Пятнашки ✨")
        self.root.configure(bg='#2c3e50')

        # Параметры анимации перемещения плиток
        self.animation_speed = 150  # Задержка в миллисекундах между кадрами анимации
        self.animating = False      # Флаг, запрещающий новые действия во время анимации

        self.size = 4 # Размер игрового поля (4x4 по умолчанию)
        self.tiles = [] # Двумерный список, хранящий текущее состояние поля (0 - пустая клетка)
        self.buttons = {} # Словарь для хранения виджетов-кнопок: ключ (row, col) -> объект Button
        self.moves = 0 # Счётчик сделанных ходов
        self.start_time = None # Время начала текущей игры (timestamp)
        self.records_file = "records.json" # Файл для хранения рекордов
        # Загружаем сохранённые рекорды из файла
        self.records = self.load_records()

        # Флаг для управления таймером (добавлено)
        self.timer_running = False

        # Цветовая схема для элементов интерфейса
        self.colors = {
            'bg': '#2c3e50',           # Цвет фона окна
            'button': '#34495e',        # Цвет обычной кнопки
            'button_active': '#3498db', # Цвет активной кнопки (нажата)
            'button_hover': '#2980b9',  # Цвет при наведении мыши
            'empty': '#1a252f',         # Цвет пустой клетки
            'text': '#ecf0f1',          # Цвет текста
            'highlight': '#2ecc71'      # Цвет подсветки при анимации/победе
        }

        # Создаём меню и основные виджеты
        self.create_menu()
        self.create_widgets()
        # Привязываем обработку клавиатурных нажатий к окну
        self.root.bind("<Key>", self.key_control)

        # Показываем приветственное окно с правилами
        self.show_welcome()

        # Запускаем новую игру
        self.new_game()

    def create_widgets(self):
        """
        Создаёт информационную панель (счётчики ходов, времени, размера поля)
        и контейнер для игрового поля.
        """
        # Верхняя панель с информацией
        self.info_frame = tk.Frame(self.root, bg=self.colors['bg'])
        self.info_frame.pack(pady=10)

        # Метка для отображения количества ходов
        self.moves_label = tk.Label(
            self.info_frame,
            text="🔄 Ходы: 0",
            font=("Arial", 14, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        self.moves_label.pack(side=tk.LEFT, padx=10)

        # Метка для отображения прошедшего времени
        self.time_label = tk.Label(
            self.info_frame,
            text="⏱️ Время: 0",
            font=("Arial", 14, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        self.time_label.pack(side=tk.LEFT, padx=10)

        # Метка для отображения текущего размера поля
        self.size_label = tk.Label(
            self.info_frame,
            text=f"📐 {self.size}x{self.size}",
            font=("Arial", 14, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        self.size_label.pack(side=tk.LEFT, padx=10)

        # Игровое поле (фрейм, в котором будут располагаться кнопки)
        self.game_frame = tk.Frame(
            self.root,
            bg=self.colors['bg'],
            highlightbackground=self.colors['button_active'],
            highlightthickness=2
        )
        self.game_frame.pack(pady=20, padx=20)

    def create_menu(self):
        """
        Создаёт главное меню с пунктами: Новая игра, Сменить уровень, Рекорды, Правила, Выход.
        """
        menubar = tk.Menu(self.root)

        game_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['button'], fg=self.colors['text'])
        game_menu.add_command(label="🆕 Новая игра", command=self.new_game)
        game_menu.add_command(label="📏 Сменить уровень", command=self.change_level)
        game_menu.add_separator()
        game_menu.add_command(label="🏆 Рекорды", command=self.show_records)
        game_menu.add_command(label="📖 Правила", command=self.show_rules)
        game_menu.add_separator()
        game_menu.add_command(label="🚪 Выход", command=self.root.quit)

        menubar.add_cascade(label="Меню", menu=game_menu)
        self.root.config(menu=menubar)

    def show_welcome(self):
        """
        Отображает приветственное окно с кратким описанием правил и управления.
        """
        welcome_text = (
            "🎮 Добро пожаловать в Пятнашки!\n\n"
            "🎯 Цель: расположить плитки по порядку от 1 до последнего числа.\n"
            "⚪ Последняя клетка должна остаться пустой.\n\n"
            "🔄 Можно двигать только плитку, которая находится рядом с пустой клеткой.\n\n"
            "🎮 Управление: мышь или клавиши W/A/S/D/↑/←/↓/→\n"
            "🏆 Побеждает тот, кто соберёт поле\n"
            "за минимальное время и количество ходов!"
        )
        messagebox.showinfo("Добро пожаловать!", welcome_text)

    def show_rules(self):
        """
        Отображает окно с подробными правилами игры.
        """
        rules_text = (
            "📋 ПРАВИЛА ИГРЫ «ПЯТНАШКИ»\n\n"
            "🎯 Цель: расположить плитки по порядку от 1 до последнего числа.\n"
            "⚪ Последняя клетка должна остаться пустой.\n\n"
            "🔄 Можно двигать только плитку, которая находится рядом с пустой клеткой.\n\n"
            "🎮 Управление:\n"
            "• Клик мышью по плитке\n"
            "• Клавиши: W/A/S/D или стрелки\n\n"
            "🏆 Побеждает тот, кто соберёт поле\n"
            "за минимальное время и количество ходов!"
        )
        messagebox.showinfo("Правила игры", rules_text)

    def load_records(self):
        """
        Загружает рекорды из JSON-файла. Если файла нет, возвращает пустой словарь.
        Формат: {"3": {"time": ..., "moves": ...}, "4": {...}}
        """
        if os.path.exists(self.records_file):
            with open(self.records_file, "r") as f:
                return json.load(f)
        return {"3": {}, "4": {}}

    def save_records(self):
        """
        Сохраняет текущие рекорды в JSON-файл.
        """
        with open(self.records_file, "w") as f:
            json.dump(self.records, f)

    def update_records(self, elapsed):
        """
        Проверяет, побит ли рекорд по времени или количеству ходов для текущего размера поля.
        Если да – обновляет запись и сохраняет в файл.
        Возвращает True, если установлен новый рекорд.
        """
        size_key = str(self.size)
        record = self.records.get(size_key, {})
        updated = False

        if "time" not in record or elapsed < record["time"]:
            record["time"] = elapsed
            updated = True

        if "moves" not in record or self.moves < record["moves"]:
            record["moves"] = self.moves
            updated = True

        if updated:
            self.records[size_key] = record
            self.save_records()
            return True
        return False

    def show_records(self):
        """
        Отображает окно с таблицей рекордов для размеров 3x3 и 4x4.
        """
        text = "🏆 ТАБЛИЦА РЕКОРДОВ\n\n"
        for size in ["3", "4"]:
            record = self.records.get(size, {})
            if record:
                text += (f"📏 {size}x{size}:\n"
                         f"   ⏱️ Время: {record.get('time', '-')} сек\n"
                         f"   🎯 Ходов: {record.get('moves', '-')}\n\n")
            else:
                text += f"📏 {size}x{size}: рекордов пока нет\n\n"

        messagebox.showinfo("Рекорды", text)

    def change_level(self):
        """
        Переключает размер поля между 3x3 и 4x4, очищает старые кнопки и начинает новую игру.
        """
        # Останавливаем старый таймер (если работал)
        self.timer_running = False

        # Удаляем все кнопки для плавного перехода
        for btn in self.buttons.values():
            btn.destroy()

        # Меняем размер (3->4 или 4->3)
        self.size = 3 if self.size == 4 else 4
        # Начинаем новую игру с новым размером
        self.new_game()

    def new_game(self):
        """
        Сбрасывает счётчики, генерирует разрешимую конфигурацию и перестраивает игровое поле.
        """
        # Останавливаем старый таймер, если он ещё работает
        self.timer_running = False

        self.moves = 0
        self.start_time = time.time()  # Запоминаем время начала игры
        self.tiles = self.generate_solvable_tiles()  # Создаём начальное состояние
        self.create_board()  # Создаём кнопки на поле
        self.update_info()   # Обновляем отображение ходов и начального времени (0 сек)

        # Запускаем обновление таймера в реальном времени
        self.start_timer()

    def start_timer(self):
        """Запускает периодическое обновление метки времени."""
        self.timer_running = True
        self.update_timer()

    def update_timer(self):
        """Обновляет метку времени каждую секунду, если таймер активен."""
        if not self.timer_running:
            return
        if self.start_time is not None:
            elapsed = int(time.time() - self.start_time)
            self.time_label.config(text=f"⏱️ Время: {elapsed}")
        # Планируем следующий вызов через 1000 мс
        self.root.after(1000, self.update_timer)

    def create_board(self):
        """
        Очищает игровую область и создаёт заново кнопки в соответствии с текущим состоянием self.tiles.
        Каждая кнопка получает обработчик нажатия, эффекты наведения.
        """
        # Удаляем все старые виджеты из game_frame
        for widget in self.game_frame.winfo_children():
            widget.destroy()

        self.buttons.clear()

        # Проходим по всем клеткам поля
        for i in range(self.size):
            for j in range(self.size):
                value = self.tiles[i][j]
                # Создаём кнопку; если значение 0 (пусто), текст будет пустым
                btn = tk.Button(
                    self.game_frame,
                    text=str(value) if value != 0 else "",
                    font=("Arial", 24, "bold"),
                    width=3,
                    height=1,
                    bg=self.colors['button'],
                    fg=self.colors['text'],
                    activebackground=self.colors['button_active'],
                    activeforeground='white',
                    relief=tk.RAISED,
                    borderwidth=3,
                    command=lambda x=i, y=j: self.move_tile(x, y)
                )

                # Привязываем эффекты при наведении мыши
                btn.bind("<Enter>", lambda e, b=btn: self.on_enter(b))
                btn.bind("<Leave>", lambda e, b=btn: self.on_leave(b))

                btn.grid(row=i, column=j, padx=2, pady=2)
                self.buttons[(i, j)] = btn

        # Обновляем метку размера поля в интерфейсе
        self.size_label.config(text=f"📐 {self.size}x{self.size}")

    def on_enter(self, button):
        """
        Обработчик наведения мыши на кнопку: изменяет цвет, если кнопка не пустая.
        """
        if button.cget('text'):  # Если кнопка содержит число (не пустая)
            button.config(bg=self.colors['button_hover'])

    def on_leave(self, button):
        """
        Обработчик ухода мыши с кнопки: возвращает исходный цвет.
        """
        if button.cget('text'):
            button.config(bg=self.colors['button'])

    def generate_solvable_tiles(self):
        """
        Генерирует случайное, но гарантированно разрешимое состояние для поля размера self.size.
        Возвращает двумерный список (self.size x self.size).
        """
        # Создаём список чисел от 1 до size*size-1 и добавляем 0 (пустая клетка)
        nums = list(range(1, self.size * self.size)) + [0]
        while True:
            random.shuffle(nums)
            # Проверяем разрешимость получившейся конфигурации
            if self.is_solvable(nums):
                break
        # Преобразуем одномерный список в двумерный
        return [nums[i * self.size:(i + 1) * self.size] for i in range(self.size)]

    def is_solvable(self, nums):
        """
        Проверяет, является ли одномерное представление головоломки разрешимым.
        Алгоритм зависит от чётности размера поля.
        """
        inv = 0
        # Подсчитываем количество инверсий (пар чисел, нарушающих порядок)
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] and nums[j] and nums[i] > nums[j]:
                    inv += 1

        # Для нечётного размера поле разрешимо, если число инверсий чётно
        if self.size % 2 == 1:
            return inv % 2 == 0
        # Для чётного размера учитываем также строку, в которой находится пустая клетка
        else:
            blank_row = nums.index(0) // self.size
            return (inv + blank_row) % 2 == 1

    def move_tile(self, x, y):
        """
        Обработчик клика по кнопке (x, y). Если клетка соседствует с пустой,
        запускает анимацию перемещения.
        """
        if self.animating:
            return  # Если анимация уже идёт, игнорируем новое действие

        bx, by = self.find_blank()  # Координаты пустой клетки
        # Проверяем, соседние ли клетки (разность координат по модулю = 1)
        if abs(bx - x) + abs(by - y) == 1:
            self.animate_move(x, y, bx, by)

    def animate_move(self, x, y, bx, by):
        """
        Запускает анимацию перемещения плитки из (x, y) в пустую клетку (bx, by).
        Изменяет цвет плитки на время анимации, затем выполняет обмен и обновляет интерфейс.
        """
        self.animating = True

        # Получаем кнопку, которая будет перемещаться
        moving_btn = self.buttons[(x, y)]
        original_color = moving_btn.cget('bg')
        # Подсвечиваем перемещаемую плитку
        moving_btn.config(bg=self.colors['highlight'])

        def complete_move():
            # Непосредственное перемещение в структуре данных
            self.tiles[bx][by], self.tiles[x][y] = self.tiles[x][y], self.tiles[bx][by]
            self.moves += 1  # Увеличиваем счётчик ходов

            # Обновляем внешний вид всех кнопок (текст и цвета)
            self.update_buttons()

            # Возвращаем исходный цвет перемещённой плитке
            moving_btn.config(bg=original_color)

            self.animating = False
            self.update_info()  # Обновляем отображение ходов (время обновляется таймером)

            # Проверяем, не достигнута ли победа
            if self.check_win():
                self.show_win()

        # Запускаем отложенное выполнение complete_move через animation_speed мс
        self.root.after(self.animation_speed, complete_move)

    def find_blank(self):
        """
        Ищет координаты (row, col) пустой клетки (значение 0) в self.tiles.
        """
        for i in range(self.size):
            for j in range(self.size):
                if self.tiles[i][j] == 0:
                    return i, j

    def update_buttons(self):
        """
        Обновляет текст и цвет всех кнопок в соответствии с текущим состоянием self.tiles.
        Пустые клетки окрашиваются в другой цвет и имеют вдавленный вид.
        """
        for i in range(self.size):
            for j in range(self.size):
                val = self.tiles[i][j]
                btn = self.buttons[(i, j)]
                btn.config(text=str(val) if val != 0 else "")

                if val == 0:
                    btn.config(bg=self.colors['empty'], relief=tk.SUNKEN)
                else:
                    btn.config(bg=self.colors['button'], relief=tk.RAISED)

    def update_info(self):
        """
        Обновляет метку с количеством ходов.
        Время обновляется автоматически таймером, поэтому здесь не трогаем time_label.
        """
        self.moves_label.config(text=f"🔄 Ходы: {self.moves}")
        # Принудительно обновим время на случай, если таймер ещё не запустился
        if self.start_time is not None:
            elapsed = int(time.time() - self.start_time)
            self.time_label.config(text=f"⏱️ Время: {elapsed}")

    def check_win(self):
        """
        Проверяет, находится ли поле в выигрышном состоянии (все числа по порядку, 0 в конце).
        """
        expected = list(range(1, self.size * self.size)) + [0]
        flat = sum(self.tiles, [])  # Преобразуем двумерный список в одномерный
        return flat == expected

    def show_win(self):
        """
        Обрабатывает событие победы: вычисляет время, обновляет рекорды, показывает сообщение,
        а также запускает эффект мигания кнопок.
        """
        # Останавливаем таймер, чтобы время зафиксировалось
        self.timer_running = False

        elapsed = int(time.time() - self.start_time)
        is_record = self.update_records(elapsed)

        self.flash_buttons()  # эффект мигания
        if is_record:
            messagebox.showinfo(
                "🎉 ПОБЕДА! НОВЫЙ РЕКОРД! 🎉",
                f"Поздравляем! Вы установили новый рекорд!\n\n"
                f"📊 Результат:\n"
                f"   🎯 Ходы: {self.moves}\n"
                f"   ⏱️ Время: {elapsed} сек"
            )
        else:
            messagebox.showinfo(
                "🎉 Победа!",
                f"Вы собрали головоломку!\n\n"
                f"📊 Результат:\n"
                f"   🎯 Ходы: {self.moves}\n"
                f"   ⏱️ Время: {elapsed} сек"
            )

    def flash_buttons(self):
        """Визуальный эффект: несколько раз меняет цвет всех кнопок на подсветку и обратно."""
        for _ in range(3):
            for btn in self.buttons.values():
                btn.config(bg=self.colors['highlight'])
            self.root.update()
            time.sleep(0.1)
            for btn in self.buttons.values():
                btn.config(bg=self.colors['button'] if btn.cget('text') else self.colors['empty'])
            self.root.update()
            time.sleep(0.1)

    def key_control(self, event):
        """Обработчик нажатий клавиш. Позволяет управлять игрой с помощью клавиш W/A/S/D или стрелок."""
        if self.animating:
            return  # Не обрабатываем нажатия во время анимации
        bx, by = self.find_blank()
        # Сопоставление клавиш с направлениями: (dx, dy) – смещение от пустой клетки к соседней
        key_map = {
            "w": (1, 0), "Up": (1, 0),
            "s": (-1, 0), "Down": (-1, 0),
            "a": (0, 1), "Left": (0, 1),
            "d": (0, -1), "Right": (0, -1)
        }
        # Проверяем, какая клавиша была нажата (event.keysym для стрелок, event.char для букв)
        if event.keysym in key_map or event.char in key_map:
            dx, dy = key_map.get(event.keysym, key_map.get(event.char))
            nx, ny = bx + dx, by + dy  # Координаты плитки, которую нужно переместить
            if 0 <= nx < self.size and 0 <= ny < self.size:
                self.move_tile(nx, ny)


if __name__ == "__main__":  # Запуск приложения
    root = tk.Tk()
    root.geometry("600x600")   # Начальный размер окна
    root.configure(bg='#2c3e50')
    game = FifteenPuzzle(root)
    root.mainloop()