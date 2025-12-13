import tkinter as tk
from tkinter import Menu, messagebox, simpledialog
import random
from base_graph import GraphManager, Vertex, Edge
from alg_vis import AlgorithmManager


class GraphVisualizer:
    """
    Основной класс визуализатора графов

    Обеспечивает графический интерфейс для создания, редактирования
    и визуализации графов и алгоритмов на них
    """

    def __init__(self, root: tk.Tk):
        """
        Инициализация визуализатора графов

        :param root: Главное окно приложения
        :type root: tk.Tk
        """
        self.root = root
        self.root.title("Graph Algorithm Visualizer v3.0")
        self.root.geometry("1000x700")
        self.root.minsize(900, 600)

        self.graph_manager = None
        self.algorithm_manager = None

        self.create_menu()
        self.create_main_layout()
        self.show_welcome_message()
        self.setup_hotkeys()

    def create_menu(self):
        """
        Создание главного меню приложения

        Меню включает:
        - Файл (новый, сохранить, загрузить, экспорт, выход)
        - Создание графа (ручное создание, генерация, очистка)
        - Алгоритмы (BFS, DFS, Дейкстры, A*, Флойд, Прима, Крускал)
        - Справка (о программе, справка, горячие клавиши, примеры)
        """
        menubar = Menu(self.root)

        filemenu = Menu(menubar, tearoff=0)
        filemenu.add_command(label="Новый граф", command=self.new_graph)
        filemenu.add_command(label="Сохранить граф (JSON)", command=self.save_graph)
        filemenu.add_command(label="Загрузить граф (JSON)", command=self.load_graph)
        filemenu.add_command(label="Экспорт в текст", command=self.export_graph)
        filemenu.add_separator()
        filemenu.add_command(label="Выход", command=self.root.quit)
        menubar.add_cascade(label="Файл", menu=filemenu)

        create_menu = Menu(menubar, tearoff=0)

        manual_submenu = Menu(create_menu, tearoff=0)
        manual_submenu.add_command(
            label="Добавить вершину", command=self.add_vertex_manual
        )
        manual_submenu.add_command(label="Добавить ребро", command=self.add_edge_manual)
        manual_submenu.add_command(
            label="Изменить вес ребра", command=self.change_weight_manual
        )
        manual_submenu.add_separator()
        manual_submenu.add_command(
            label="Удалить вершину", command=self.delete_vertex_manual
        )
        manual_submenu.add_command(
            label="Удалить ребро", command=self.delete_edge_manual
        )
        create_menu.add_cascade(label="Ручное создание", menu=manual_submenu)

        create_menu.add_separator()

        generate_submenu = Menu(create_menu, tearoff=0)
        generate_submenu.add_command(
            label="Полный граф (K5)", command=lambda: self.generate_graph_type("K5")
        )
        generate_submenu.add_command(
            label="Дерево", command=lambda: self.generate_graph_type("Дерево")
        )
        generate_submenu.add_command(
            label="Цикл", command=lambda: self.generate_graph_type("Цикл")
        )
        generate_submenu.add_command(
            label="Двудольный граф",
            command=lambda: self.generate_graph_type("Двудольн."),
        )
        generate_submenu.add_command(
            label="Случайный граф", command=lambda: self.generate_graph_type("Случ.")
        )
        generate_submenu.add_separator()
        generate_submenu.add_command(
            label="Создать по матрице", command=self.generate_from_matrix
        )
        generate_submenu.add_command(
            label="Создать по списку рёбер", command=self.generate_from_edge_list
        )
        create_menu.add_cascade(label="Генерация графов", menu=generate_submenu)

        create_menu.add_separator()
        create_menu.add_command(label="Очистить граф", command=self.clear_graph)
        create_menu.add_command(
            label="Переключить ориентацию", command=self.toggle_directed
        )

        menubar.add_cascade(label="Создание графа", menu=create_menu)

        algo_menu = Menu(menubar, tearoff=0)
        algo_menu.add_command(label="BFS", command=lambda: self.select_algorithm("BFS"))
        algo_menu.add_command(label="DFS", command=lambda: self.select_algorithm("DFS"))
        algo_menu.add_command(
            label="Дейкстры", command=lambda: self.select_algorithm("Дейкстры")
        )
        algo_menu.add_command(label="A*", command=lambda: self.select_algorithm("A*"))
        algo_menu.add_command(
            label="Флойд-Уоршелл", command=lambda: self.select_algorithm("Флойд")
        )
        algo_menu.add_command(
            label="Прима", command=lambda: self.select_algorithm("Прима")
        )
        algo_menu.add_command(
            label="Крускала", command=lambda: self.select_algorithm("Крускал")
        )
        algo_menu.add_separator()
        algo_menu.add_command(label="Запустить алгоритм", command=self.run_algorithm)
        algo_menu.add_command(label="Сбросить алгоритм", command=self.reset_algorithm)
        menubar.add_cascade(label="Алгоритмы", menu=algo_menu)

        help_menu = Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self.about)
        help_menu.add_command(label="Справка", command=self.help)
        help_menu.add_command(label="Горячие клавиши", command=self.show_hotkeys)
        help_menu.add_command(label="Примеры графов", command=self.show_examples)
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.root.config(menu=menubar)

    def create_main_layout(self):
        """
        Создание компактного макета интерфейса

        Интерфейс разделен на две части:
        - Левая часть (шире): холст для отображения графа
        - Правая часть (фиксированная ширина): панель управления алгоритмами
        """
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True)

        left_container = tk.Frame(main_container, bg="white")
        left_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right_container = tk.Frame(main_container, bg="lightgray", width=320)
        right_container.pack(side=tk.RIGHT, fill=tk.Y)
        right_container.pack_propagate(False)

        self.graph_manager = GraphManager(left_container)
        self.algorithm_manager = AlgorithmManager(right_container, self.graph_manager)

    def select_algorithm(self, algorithm):
        """
        Выбор алгоритма из меню

        :param algorithm: Название алгоритма для выбора
        :type algorithm: str
        """
        if hasattr(self, "algorithm_manager") and self.algorithm_manager:
            algorithm_map = {
                "BFS": "BFS",
                "DFS": "DFS",
                "Дейкстры": "Дейкстры",
                "A*": "A*",
                "Флойд": "Флойд",
                "Прима": "Прима",
                "Крускал": "Крускал",
            }

            if algorithm in algorithm_map:
                self.algorithm_manager.selected_algorithm.set(algorithm_map[algorithm])
                self.algorithm_manager.on_algorithm_selected()
                messagebox.showinfo(
                    "Алгоритм выбран", f"Выбран алгоритм: {algorithm}", parent=self.root
                )

    def run_algorithm(self):
        """
        Запуск алгоритма из меню

        Проверяет наличие графа перед запуском алгоритма

        :raises Warning: Если граф не создан
        """
        if hasattr(self, "algorithm_manager") and self.algorithm_manager:
            if not self.graph_manager.vertices:
                messagebox.showwarning(
                    "Ошибка", "Сначала создайте граф!", parent=self.root
                )
                return
            self.algorithm_manager.run_algorithm()

    def reset_algorithm(self):
        """
        Сброс алгоритма из меню

        Возвращает граф к исходному состоянию
        """
        if hasattr(self, "algorithm_manager") and self.algorithm_manager:
            self.algorithm_manager.reset_algorithm()

    def add_vertex_manual(self):
        """
        Ручное добавление вершины через диалоговое окно

        Запрашивает у пользователя:
        - Координаты X и Y
        - Цвет вершины
        """
        if not hasattr(self, "graph_manager"):
            return

        x = simpledialog.askinteger(
            "Добавить вершину",
            "Введите координату X (50-750):",
            parent=self.root,
            initialvalue=random.randint(50, 750),
            minvalue=50,
            maxvalue=750,
        )
        if x is None:
            return

        y = simpledialog.askinteger(
            "Добавить вершину",
            "Введите координату Y (50-550):",
            parent=self.root,
            initialvalue=random.randint(50, 550),
            minvalue=50,
            maxvalue=550,
        )
        if y is None:
            return

        color = simpledialog.askstring(
            "Добавить вершину",
            "Введите цвет (например: lightblue, red, #FFCCCC):",
            parent=self.root,
            initialvalue="lightblue",
        )

        vertex = Vertex(self.graph_manager.canvas, x, y, color=color or "lightblue")
        vertex.set_index(len(self.graph_manager.vertices))
        self.graph_manager.vertices.append(vertex)

        messagebox.showinfo(
            "Успех", f"Вершина добавлена в позиции ({x}, {y})", parent=self.root
        )

    def add_edge_manual(self):
        """
        Ручное добавление ребра через диалоговое окно

        Запрашивает у пользователя:
        - Номера вершин для соединения
        - Вес ребра

        :raises Warning: Если недостаточно вершин или ребро уже существует
        """
        if not hasattr(self, "graph_manager") or len(self.graph_manager.vertices) < 2:
            messagebox.showwarning(
                "Ошибка", "Недостаточно вершин для создания ребра", parent=self.root
            )
            return

        vertices_info = "\n".join(
            [f"{i}: ({v.x}, {v.y})" for i, v in enumerate(self.graph_manager.vertices)]
        )

        edge_info = simpledialog.askstring(
            "Добавить ребро",
            f"Доступные вершины:\n{vertices_info}\n\n"
            "Введите номера вершин через пробел (например: 0 1):",
            parent=self.root,
        )
        if not edge_info:
            return

        try:
            v1_idx, v2_idx = map(int, edge_info.strip().split())
            if (
                v1_idx < 0
                or v1_idx >= len(self.graph_manager.vertices)
                or v2_idx < 0
                or v2_idx >= len(self.graph_manager.vertices)
            ):
                messagebox.showerror(
                    "Ошибка", "Неверные номера вершин", parent=self.root
                )
                return

            v1 = self.graph_manager.vertices[v1_idx]
            v2 = self.graph_manager.vertices[v2_idx]

            for edge in self.graph_manager.edges:
                if (edge.v1 == v1 and edge.v2 == v2) or (
                    edge.v2 == v1 and edge.v1 == v2
                ):
                    messagebox.showwarning(
                        "Внимание", "Ребро уже существует", parent=self.root
                    )
                    return

            weight = simpledialog.askinteger(
                "Вес ребра",
                "Введите вес ребра:",
                parent=self.root,
                initialvalue=1,
                minvalue=1,
                maxvalue=1000,
            )
            if weight is None:
                return

            edge = Edge(
                self.graph_manager.canvas,
                v1,
                v2,
                weight=weight,
                directed=self.graph_manager.directed,
            )
            self.graph_manager.edges.append(edge)
            v1.add_edge(edge)
            v2.add_edge(edge)

            messagebox.showinfo(
                "Успех",
                f"Ребро добавлено: {v1_idx} - {v2_idx} (вес: {weight})",
                parent=self.root,
            )

        except ValueError:
            messagebox.showerror(
                "Ошибка", "Введите два числа через пробел", parent=self.root
            )

    def change_weight_manual(self):
        """
        Ручное изменение веса ребра

        Запрашивает у пользователя:
        - Номер ребра для изменения
        - Новый вес

        :raises Warning: Если нет рёбер для изменения
        """
        if not hasattr(self, "graph_manager") or not self.graph_manager.edges:
            messagebox.showwarning(
                "Ошибка", "Нет рёбер для изменения", parent=self.root
            )
            return

        edges_info = "\n".join(
            [
                f"{i}: {self.graph_manager.vertices.index(e.v1)}-"
                f"{self.graph_manager.vertices.index(e.v2)} (вес: {e.weight})"
                for i, e in enumerate(self.graph_manager.edges)
            ]
        )

        edge_idx = simpledialog.askinteger(
            "Изменить вес ребра",
            f"Доступные рёбра:\n{edges_info}\n\n" "Введите номер ребра:",
            parent=self.root,
        )
        if edge_idx is None:
            return

        if edge_idx < 0 or edge_idx >= len(self.graph_manager.edges):
            messagebox.showerror("Ошибка", "Неверный номер ребра", parent=self.root)
            return

        edge = self.graph_manager.edges[edge_idx]

        new_weight = simpledialog.askinteger(
            "Новый вес",
            f"Текущий вес: {edge.weight}\nВведите новый вес:",
            parent=self.root,
            initialvalue=edge.weight,
            minvalue=1,
            maxvalue=1000,
        )
        if new_weight is None:
            return

        edge.update_weight(new_weight)
        messagebox.showinfo(
            "Успех", f"Вес ребра изменен на {new_weight}", parent=self.root
        )

    def delete_vertex_manual(self):
        """
        Ручное удаление вершины

        Запрашивает у пользователя номер вершины для удаления
        Также удаляет все связанные рёбра

        :raises Warning: Если нет вершин для удаления
        """
        if not hasattr(self, "graph_manager") or not self.graph_manager.vertices:
            messagebox.showwarning(
                "Ошибка", "Нет вершин для удаления", parent=self.root
            )
            return

        vertices_info = "\n".join(
            [f"{i}: ({v.x}, {v.y})" for i, v in enumerate(self.graph_manager.vertices)]
        )

        vertex_idx = simpledialog.askinteger(
            "Удалить вершину",
            f"Доступные вершины:\n{vertices_info}\n\n" "Введите номер вершины:",
            parent=self.root,
        )
        if vertex_idx is None:
            return

        if vertex_idx < 0 or vertex_idx >= len(self.graph_manager.vertices):
            messagebox.showerror("Ошибка", "Неверный номер вершины", parent=self.root)
            return

        vertex = self.graph_manager.vertices[vertex_idx]
        self.graph_manager.delete_vertex(vertex)

        messagebox.showinfo("Успех", f"Вершина {vertex_idx} удалена", parent=self.root)

    def delete_edge_manual(self):
        """
        Ручное удаление ребра

        Запрашивает у пользователя номер ребра для удаления

        :raises Warning: Если нет рёбер для удаления
        """
        if not hasattr(self, "graph_manager") or not self.graph_manager.edges:
            messagebox.showwarning("Ошибка", "Нет рёбер для удаления", parent=self.root)
            return

        edges_info = "\n".join(
            [
                f"{i}: {self.graph_manager.vertices.index(e.v1)}-"
                f"{self.graph_manager.vertices.index(e.v2)}"
                for i, e in enumerate(self.graph_manager.edges)
            ]
        )

        edge_idx = simpledialog.askinteger(
            "Удалить ребро",
            f"Доступные рёбра:\n{edges_info}\n\n" "Введите номер ребра:",
            parent=self.root,
        )
        if edge_idx is None:
            return

        if edge_idx < 0 or edge_idx >= len(self.graph_manager.edges):
            messagebox.showerror("Ошибка", "Неверный номер ребра", parent=self.root)
            return

        edge = self.graph_manager.edges[edge_idx]
        self.graph_manager.delete_edge(edge)

        messagebox.showinfo("Успех", f"Ребро {edge_idx} удалено", parent=self.root)

    def generate_graph_type(self, graph_type):
        """
        Генерация графа указанного типа

        :param graph_type: Тип графа для генерации
        :type graph_type: str

        Доступные типы:
        - "K5": Полный граф
        - "Дерево": Дерево
        - "Цикл": Циклический граф
        - "Двудольн.": Двудольный граф
        - "Случ.": Случайный граф
        """
        if not hasattr(self, "graph_manager"):
            return

        num_vertices = simpledialog.askinteger(
            "Количество вершин",
            f"Введите количество вершин для {graph_type}:",
            parent=self.root,
            initialvalue=5 if graph_type == "K5" else 7,
            minvalue=2,
            maxvalue=20,
        )
        if num_vertices is None:
            return

        if graph_type == "K5":
            self.graph_manager.generate_complete_graph(num_vertices)
        elif graph_type == "Дерево":
            self.graph_manager.generate_tree(num_vertices)
        elif graph_type == "Цикл":
            self.graph_manager.generate_cycle(num_vertices)
        elif graph_type == "Двудольн.":
            self.graph_manager.generate_bipartite_graph(num_vertices)
        elif graph_type == "Случ.":
            self.graph_manager.generate_random_graph(num_vertices)

        messagebox.showinfo(
            "Успех",
            f"Граф '{graph_type}' сгенерирован ({num_vertices} вершин)",
            parent=self.root,
        )

    def generate_from_matrix(self):
        """
        Создание графа из матрицы смежности

        :note: Функция находится в разработке
        """
        messagebox.showinfo("Информация", "Функция в разработке", parent=self.root)

    def generate_from_edge_list(self):
        """
        Создание графа из списка рёбер

        :note: Функция находится в разработке
        """
        messagebox.showinfo("Информация", "Функция в разработке", parent=self.root)

    def new_graph(self):
        """
        Создание нового графа

        Запрашивает подтверждение у пользователя
        Удаляет текущий граф при подтверждении
        """
        if messagebox.askyesno(
            "Новый граф", "Вы уверены? Текущий граф будет удален.", parent=self.root
        ):
            if hasattr(self, "graph_manager") and self.graph_manager:
                self.graph_manager.clear_graph()

    def save_graph(self):
        """
        Сохранение графа в JSON файл

        Использует метод GraphManager.save_to_json()
        """
        if hasattr(self, "graph_manager") and self.graph_manager:
            self.graph_manager.save_to_json()

    def load_graph(self):
        """
        Загрузка графа из JSON файла

        Использует метод GraphManager.load_from_json()
        """
        if hasattr(self, "graph_manager") and self.graph_manager:
            self.graph_manager.load_from_json()

    def export_graph(self):
        """
        Экспорт графа в текстовый формат

        Использует метод GraphManager.export_to_text()
        """
        if hasattr(self, "graph_manager") and self.graph_manager:
            self.graph_manager.export_to_text()

    def clear_graph(self):
        """
        Очистка графа

        Удаляет все вершины и рёбра с холста
        """
        if hasattr(self, "graph_manager") and self.graph_manager:
            self.graph_manager.clear_graph()

    def toggle_directed(self):
        """
        Переключение ориентации графа

        Изменяет все рёбра между ориентированными и неориентированными
        """
        if hasattr(self, "graph_manager") and self.graph_manager:
            self.graph_manager.toggle_directed()

    def about(self):
        """
        Показ информации о программе

        Отображает диалоговое окно с информацией:
        - Название и версия
        - Назначение программы
        - Авторские права
        """
        messagebox.showinfo(
            "О программе",
            "Graph Algorithm Visualizer v3.0\n\n"
            "Визуализатор графов и алгоритмов на них\n"
            "Разработано для учебных целей\n\n"
            "© 2024 Graph Visualizer Project",
            parent=self.root,
        )

    def show_examples(self):
        """
        Показ примеров графов

        Отображает диалоговое окно с текстовыми примерами
        различных типов графов и их структурой
        """
        examples_text = """
        ПРИМЕРЫ ГРАФОВ:

        1. ПРОСТОЙ ГРАФ (3 вершины):
           0---1
            \\ /
             2
           Рёбра: 0-1, 0-2, 1-2

        2. ДЕРЕВО (5 вершин):
               0
              / \\
             1   2
            /     \\
           3       4
           Рёбра: 0-1, 0-2, 1-3, 2-4

        3. ЦИКЛ (4 вершины):
           0---1
           |   |
           3---2
           Рёбра: 0-1, 1-2, 2-3, 3-0

        4. ПОЛНЫЙ ГРАФ K4:
           0---1
           |\\/|
           |/\\|
           2---3
           Все вершины соединены со всеми

        Для создания примеров используйте меню "Создание графа"
        """
        messagebox.showinfo("Примеры графов", examples_text, parent=self.root)

    def help(self):
        """
        Показ справочной информации

        Отображает диалоговое окно с инструкциями по использованию программы:
        - Создание графа
        - Работа с алгоритмами
        - Визуализация
        - Сохранение результатов
        """
        help_text = """
        КАК ПОЛЬЗОВАТЬСЯ ПРОГРАММОЙ:

        1. СОЗДАНИЕ ГРАФА:
           • Используйте меню "Создание графа"
           • Ручное создание: добавление вершин и рёбер
           • Генерация: автоматическое создание графов разных типов
           • Импорт: загрузка из JSON файла

        2. РАБОТА С АЛГОРИТМАМИ:
           • Выберите алгоритм в меню "Алгоритмы"
           • Или выберите в правой панели
           • Установите параметры (стартовая/конечная вершина)
           • Нажмите "Запустить алгоритм"

        3. ВИЗУАЛИЗАЦИЯ:
           • Алгоритмы выполняются с анимацией
           • Текущие вершины подсвечиваются
           • Найденные пути выделяются цветом
           • Можно показывать структуры данных

        4. СОХРАНЕНИЕ РЕЗУЛЬТАТОВ:
           • Сохраняйте графы в JSON
           • Экспортируйте в текстовый формат
           • Делайте скриншоты визуализации
        """
        messagebox.showinfo("Справка", help_text, parent=self.root)

    def show_hotkeys(self):
        """
        Показ горячих клавиш

        Отображает диалоговое окно со списком всех горячих клавиш программы:
        - Режимы работы
        - Файловые операции
        - Работа с вершинами
        - Управление алгоритмами
        - Навигация по меню
        """
        hotkeys_text = """
        ГОРЯЧИЕ КЛАВИШИ:

        РЕЖИМЫ РАБОТЫ:
        • V - Режим добавления вершин
        • E - Режим добавления рёбер
        • D - Режим удаления элементов

        ФАЙЛОВЫЕ ОПЕРАЦИИ:
        • Ctrl+S - Сохранить граф (JSON)
        • Ctrl+O - Загрузить граф (JSON)

        РАБОТА С ВЕРШИНАМИ:
        • ЛКМ на вершине - выбрать вершину
        • Перетаскивание ЛКМ - переместить вершину
        • ПКМ двойной клик на ребре - изменить вес

        АЛГОРИТМЫ:
        • F1 - Показать справку
        • Esc - Прервать выполнение алгоритма

        МЕНЮ:
        • Alt+F - Меню Файл
        • Alt+C - Меню Создание графа
        • Alt+A - Меню Алгоритмы
        • Alt+S - Меню Справка
        """
        messagebox.showinfo("Горячие клавиши", hotkeys_text, parent=self.root)

    def setup_hotkeys(self):
        """
        Настройка горячих клавиш

        Привязывает клавиши к соответствующим функциям:
        - V/E/D: Режимы работы
        - Ctrl+S/Ctrl+O: Файловые операции
        - F1: Справка
        - Esc: Отмена алгоритма
        """

        def set_vertex_mode(event=None):
            if hasattr(self, "graph_manager") and self.graph_manager:
                self.graph_manager.set_vertex_mode()

        def set_edge_mode(event=None):
            if hasattr(self, "graph_manager") and self.graph_manager:
                self.graph_manager.set_edge_mode()

        def set_delete_mode(event=None):
            if hasattr(self, "graph_manager") and self.graph_manager:
                self.graph_manager.set_delete_mode()

        self.root.bind("<v>", set_vertex_mode)
        self.root.bind("<V>", set_vertex_mode)
        self.root.bind("<e>", set_edge_mode)
        self.root.bind("<E>", set_edge_mode)
        self.root.bind("<d>", set_delete_mode)
        self.root.bind("<D>", set_delete_mode)
        self.root.bind("<Control-s>", lambda e: self.save_graph())
        self.root.bind("<Control-o>", lambda e: self.load_graph())
        self.root.bind("<F1>", lambda e: self.help())
        self.root.bind("<Escape>", lambda e: self.cancel_algorithm())

    def cancel_algorithm(self):
        """
        Отмена выполнения алгоритма

        Прерывает выполнение текущего алгоритма и сбрасывает цвета графа
        """
        if hasattr(self, "algorithm_manager") and self.algorithm_manager:
            self.algorithm_manager.is_running = False
            self.graph_manager.reset_graph_colors()

    def show_welcome_message(self):
        """
        Показ приветственного сообщения

        Отображает диалоговое окно с краткой информацией о программе:
        - Новые возможности
        - Основные функции
        - Горячие клавиши
        """
        welcome_text = """
        Graph Algorithm Visualizer v3.0

        Новые возможности:
        • Полное меню для создания графов
        • Ручное и автоматическое создание
        • Импорт из матрицы и списка рёбер
        • 7 алгоритмов с визуализацией

        Начните с меню "Создание графа" или загрузите пример.

        Горячие клавиши:
        • V - Добавление вершин
        • E - Добавление рёбер
        • D - Режим удаления
        • Ctrl+S - Сохранить граф
        • Ctrl+O - Загрузить граф
        • F1 - Справка
        """
        messagebox.showinfo("Добро пожаловать!", welcome_text, parent=self.root)


def main():
    """
    Главная функция запуска приложения

    Создает главное окно Tkinter и запускает приложение
    """
    root = tk.Tk()
    app = GraphVisualizer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
