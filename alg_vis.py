import heapq
import random
import time
import tkinter as tk
from collections import deque
from tkinter import messagebox, ttk
from typing import Optional, Any, Union
from base_graph import GraphManager, Vertex, Edge


class AlgorithmManager:
    """
    Менеджер алгоритмов для визуализации графовых алгоритмов

    Управляет выбором, запуском и отображением результатов алгоритмов
    """

    def __init__(self, parent_container: tk.Frame, graph_manager: GraphManager):
        """
        Инициализация менеджера алгоритмов.

        :param parent_container: Родительский контейнер для размещения виджетов
        :type parent_container: tk.Frame

        :param graph_manager: Менеджер графа для работы с вершинами и рёбрами
        :type graph_manager: GraphManager
        """
        self.graph_manager = graph_manager
        self.container = parent_container

        self.root = self.get_root_window(parent_container)

        self.selected_algorithm = tk.StringVar(value="BFS")
        self.start_vertex: Optional[Vertex] = None
        self.end_vertex: Optional[Vertex] = None
        self.is_selecting_start = False
        self.is_selecting_end = False
        self.animation_speed = tk.DoubleVar(value=500)
        self.show_data_structures = tk.BooleanVar(value=False)
        self.is_running = False

        self.start_label: Optional[tk.Label] = None
        self.end_label: Optional[tk.Label] = None
        self.end_button: Optional[tk.Button] = None
        self.algorithm_combo: Optional[ttk.Combobox] = None
        self.speed_slider: Optional[tk.Scale] = None
        self.data_structure_frame: Optional[tk.LabelFrame] = None
        self.data_structure_text: Optional[tk.Text] = None
        self.end_frame: Optional[tk.Frame] = None  # Инициализация здесь

        self.setup_ui()

    @staticmethod
    def get_root_window(widget: tk.Widget) -> Union[tk.Tk, tk.Toplevel]:
        """
        Статический метод для получения корневого окна из виджета

        :param widget: Виджет для поиска корневого окна
        :type widget: tk.Widget

        :return: Корневое окно приложения
        :rtype: tk.Tk или tk.Toplevel
        """
        parent = widget.master
        while parent and not isinstance(parent, (tk.Tk, tk.Toplevel)):
            parent = parent.master
        return parent

    def setup_ui(self):
        """
        Настраивает компактный интерфейс для управления алгоритмами

        Создает панель управления с:
        - Выбором алгоритма
        - Выбором вершин
        - Настройками визуализации
        - Элементами управления
        """
        main_frame = tk.Frame(self.container, width=320, bg="lightgray")
        main_frame.pack(fill=tk.BOTH, expand=True)
        main_frame.pack_propagate(False)

        title_frame = tk.Frame(main_frame, bg="lightgray", height=30)
        title_frame.pack(fill=tk.X, pady=2)
        title_frame.pack_propagate(False)

        tk.Label(
            title_frame, text="АЛГОРИТМЫ", font=("Arial", 12, "bold"), bg="lightgray"
        ).pack(pady=5)

        algo_frame = tk.LabelFrame(
            main_frame, text=" Выбор алгоритма ", padx=5, pady=5, bg="lightgray"
        )
        algo_frame.pack(fill=tk.X, padx=5, pady=2)

        algorithms_frame = tk.Frame(algo_frame, bg="lightgray")
        algorithms_frame.pack()

        algorithms = [
            ("BFS", "BFS"),
            ("DFS", "DFS"),
            ("Дейкстры", "Дейкстры"),
            ("A*", "A*"),
            ("Флойд", "Флойд"),
            ("Прима", "Прима"),
            ("Крускал", "Крускал"),
        ]

        row1 = tk.Frame(algorithms_frame, bg="lightgray")
        row1.pack()
        for text, value in algorithms[:4]:
            rb = tk.Radiobutton(
                row1,
                text=text,
                variable=self.selected_algorithm,
                value=value,
                bg="lightgray",
                command=self.on_algorithm_selected,
            )
            rb.pack(side=tk.LEFT, padx=3)

        row2 = tk.Frame(algorithms_frame, bg="lightgray")
        row2.pack(pady=2)
        for text, value in algorithms[4:]:
            rb = tk.Radiobutton(
                row2,
                text=text,
                variable=self.selected_algorithm,
                value=value,
                bg="lightgray",
                command=self.on_algorithm_selected,
            )
            rb.pack(side=tk.LEFT, padx=3)

        params_frame = tk.LabelFrame(
            main_frame, text=" Параметры ", padx=5, pady=5, bg="lightgray"
        )
        params_frame.pack(fill=tk.X, padx=5, pady=2)

        start_frame = tk.Frame(params_frame, bg="lightgray")
        start_frame.pack(fill=tk.X, pady=2)

        tk.Button(
            start_frame, text="Старт", command=self.select_start_vertex, width=6
        ).pack(side=tk.LEFT, padx=2)
        self.start_label = tk.Label(
            start_frame,
            text="Не выб.",
            width=10,
            anchor="w",
            bg="lightgray",
            relief="sunken",
        )
        self.start_label.pack(side=tk.LEFT, padx=2)

        self.end_frame = tk.Frame(
            params_frame, bg="lightgray"
        )  # Теперь инициализирован

        self.end_button = tk.Button(
            self.end_frame, text="Цель", command=self.select_end_vertex, width=6
        )
        self.end_button.pack(side=tk.LEFT, padx=2)
        self.end_label = tk.Label(
            self.end_frame,
            text="Не выб.",
            width=10,
            anchor="w",
            bg="lightgray",
            relief="sunken",
        )
        self.end_label.pack(side=tk.LEFT, padx=2)

        tk.Button(
            params_frame,
            text="Случайные точки",
            command=self.select_random_vertices,
            width=20,
        ).pack(pady=2)

        vis_frame = tk.LabelFrame(
            main_frame, text=" Настройки ", padx=5, pady=5, bg="lightgray"
        )
        vis_frame.pack(fill=tk.X, padx=5, pady=2)

        speed_frame = tk.Frame(vis_frame, bg="lightgray")
        speed_frame.pack(fill=tk.X, pady=2)

        tk.Label(speed_frame, text="Скорость:", bg="lightgray").pack(
            side=tk.LEFT, padx=2
        )
        self.speed_slider = tk.Scale(
            speed_frame,
            from_=1000,
            to=100,
            variable=self.animation_speed,
            orient=tk.HORIZONTAL,
            length=100,
            showvalue=False,
            bg="lightgray",
        )
        self.speed_slider.pack(side=tk.LEFT, padx=2)

        tk.Label(speed_frame, text="М", bg="lightgray").pack(side=tk.LEFT)
        tk.Label(speed_frame, text="Б", bg="lightgray").pack(side=tk.RIGHT, padx=10)

        tk.Checkbutton(
            vis_frame,
            text="Структуры данных",
            variable=self.show_data_structures,
            bg="lightgray",
        ).pack(pady=2)

        control_frame = tk.Frame(main_frame, bg="lightgray", height=50)
        control_frame.pack(fill=tk.X, pady=5)
        control_frame.pack_propagate(False)

        tk.Button(
            control_frame,
            text="▶ Запустить",
            command=self.run_algorithm,
            bg="lightgreen",
            width=12,
            height=1,
        ).pack(side=tk.LEFT, padx=10)
        tk.Button(
            control_frame,
            text="↺ Сбросить",
            command=self.reset_algorithm,
            bg="lightcoral",
            width=12,
            height=1,
        ).pack(side=tk.RIGHT, padx=10)

        self.data_structure_frame = tk.LabelFrame(
            main_frame, text=" Структуры данных ", padx=5, pady=5, bg="lightgray"
        )

        self.data_structure_text = tk.Text(
            self.data_structure_frame,
            height=6,
            width=30,
            state=tk.DISABLED,
            font=("Courier", 8),
        )
        self.data_structure_text.pack(fill=tk.BOTH, expand=True)

        self.on_algorithm_selected()

    def on_algorithm_selected(self, _: Optional[tk.Event] = None):
        """
        Обновляет интерфейс при выборе алгоритма

        Показывает или скрывает элементы управления в зависимости от типа алгоритма

        :param _: Событие выбора алгоритма (не используется)
        :type _: tk.Event или None
        """
        algorithm = self.selected_algorithm.get()

        if algorithm in ["Дейкстры", "A*"]:
            self.end_frame.pack(fill=tk.X, pady=5)
        else:
            self.end_frame.pack_forget()

        self.start_vertex = None
        self.end_vertex = None
        if self.start_label:
            self.start_label.config(text="Не выбрана")
        if self.end_label:
            self.end_label.config(text="Не выбрана")

    def select_start_vertex(self):
        """
        Активирует режим выбора начальной вершины

        После вызова ожидает клик пользователя на вершине графа
        """
        self.is_selecting_start = True
        self.is_selecting_end = False
        messagebox.showinfo(
            "Выбор вершины",
            "Кликните на вершину для выбора стартовой точки",
            parent=self.root,
        )

    def select_end_vertex(self):
        """
        Активирует режим выбора конечной вершины

        После вызова ожидает клик пользователя на вершине графа
        """
        self.is_selecting_start = False
        self.is_selecting_end = True
        messagebox.showinfo(
            "Выбор вершины",
            "Кликните на вершину для выбора конечной точки",
            parent=self.root,
        )

    def handle_vertex_click(self, vertex: Vertex):
        """
        Обрабатывает клик по вершине при выборе точек

        :param vertex: Вершина, по которой произведен клик
        :type vertex: Vertex
        """
        if self.is_selecting_start:
            self.start_vertex = vertex
            if self.start_label:
                self.start_label.config(text=f"Вершина {vertex.index}")
            self.is_selecting_start = False
            messagebox.showinfo(
                "Успех", f"Начальная вершина: {vertex.index}", parent=self.root
            )

        elif self.is_selecting_end:
            self.end_vertex = vertex
            if self.end_label:
                self.end_label.config(text=f"Вершина {vertex.index}")
            self.is_selecting_end = False
            messagebox.showinfo(
                "Успех", f"Конечная вершина: {vertex.index}", parent=self.root
            )

    def select_random_vertices(self):
        """
        Выбирает случайные вершины для начала и конца

        Использует две случайные вершины из графа и подсвечивает их

        :raises Warning: Если в графе недостаточно вершин
        """
        if len(self.graph_manager.vertices) < 2:
            messagebox.showwarning(
                "Ошибка", "Недостаточно вершин в графе", parent=self.root
            )
            return

        indices = random.sample(range(len(self.graph_manager.vertices)), 2)
        self.start_vertex = self.graph_manager.vertices[indices[0]]
        self.end_vertex = self.graph_manager.vertices[indices[1]]

        if self.start_label:
            self.start_label.config(text=f"Вершина {indices[0]}")
        if self.end_label:
            self.end_label.config(text=f"Вершина {indices[1]}")

        self.graph_manager.reset_graph_colors()
        self.start_vertex.set_color("green")
        if self.end_vertex:
            self.end_vertex.set_color("red")

    def run_algorithm(self):
        """
        Запускает выбранный алгоритм

        Проверяет наличие необходимых параметров и запускает соответствующий алгоритм
        :raises Warning: Если алгоритм уже выполняется или не выбраны необходимые вершины
        """
        if self.is_running:
            messagebox.showwarning(
                "Внимание", "Алгоритм уже выполняется", parent=self.root
            )
            return

        if not self.start_vertex:
            messagebox.showwarning(
                "Ошибка", "Выберите начальную вершину", parent=self.root
            )
            return

        algorithm = self.selected_algorithm.get()
        self.graph_manager.reset_graph_colors()

        self.start_vertex.set_color("green")
        if self.end_vertex:
            self.end_vertex.set_color("red")

        self.is_running = True

        if algorithm == "BFS":
            self.run_bfs()
        elif algorithm == "DFS":
            self.run_dfs()
        elif algorithm == "Дейкстры":
            if not self.end_vertex:
                messagebox.showwarning(
                    "Ошибка", "Выберите конечную вершину", parent=self.root
                )
                self.is_running = False
                return
            self.run_dijkstra()
        elif algorithm == "A*":
            if not self.end_vertex:
                messagebox.showwarning(
                    "Ошибка", "Выберите конечную вершину", parent=self.root
                )
                self.is_running = False
                return
            self.run_a_star()
        elif algorithm == "Флойд":
            self.run_floyd_warshall()
        elif algorithm == "Прима":
            self.run_prim()
        elif algorithm == "Крускал":
            self.run_kruskal()
        else:
            messagebox.showwarning("Ошибка", "Алгоритм не реализован", parent=self.root)
            self.is_running = False

    def reset_algorithm(self):
        """
        Сбрасывает выполнение алгоритма
        Останавливает выполнение, сбрасывает цвета графа и очищает выбранные вершины
        """
        self.is_running = False
        self.graph_manager.reset_graph_colors()
        self.start_vertex = None
        self.end_vertex = None
        if self.start_label:
            self.start_label.config(text="Не выбрана")
        if self.end_label:
            self.end_label.config(text="Не выбрана")

        if self.data_structure_frame and self.data_structure_frame.winfo_ismapped():
            self.data_structure_frame.pack_forget()

    def update_data_structure_display(self, data: Any, title: str = ""):
        """
        Обновляет отображение структур данных в интерфейсе

        :param data: Данные для отображения (список, словарь, множество и т.д.)
        :type data: Any
        :param title: Заголовок для отображаемых данных
        :type title: str
        """
        if not self.show_data_structures.get():
            return

        if not self.data_structure_frame.winfo_ismapped():
            self.data_structure_frame.pack(fill=tk.X, pady=5)

        if not self.data_structure_text:
            return

        self.data_structure_text.config(state=tk.NORMAL)
        self.data_structure_text.delete(1.0, tk.END)

        if title:
            self.data_structure_text.insert(tk.END, f"{title}\n{'-' * 30}\n")

        if isinstance(data, (list, deque)):
            for i, item in enumerate(data):
                self.data_structure_text.insert(tk.END, f"{i}: {item}\n")
        elif isinstance(data, dict):
            for key, value in data.items():
                self.data_structure_text.insert(tk.END, f"{key}: {value}\n")
        elif isinstance(data, set):
            for item in sorted(data):
                self.data_structure_text.insert(tk.END, f"{item}\n")
        else:
            self.data_structure_text.insert(tk.END, str(data))

        self.data_structure_text.config(state=tk.DISABLED)
        self.data_structure_text.see(tk.END)

    def animate_step(self, delay: Optional[int] = None):
        """
        Выполняет паузу для анимации алгоритма

        :param delay: Длительность паузы в миллисекундах
                Если None, используется значение из настроек
        :type delay: int или None
        """
        if delay is None:
            delay = int(self.animation_speed.get())

        self.root.update()
        time.sleep(delay / 1000.0)

    def _reset_vertex_color(self, vertex_idx: int):
        """
        Общая функция для сброса цвета вершины
        :param vertex_idx: Индекс вершины
        """
        self.graph_manager.vertices[vertex_idx].set_color("lightblue")

    def run_bfs(self):
        """
        Выполняет алгоритм BFS (поиск в ширину)

        Алгоритм обходит граф в ширину, начиная с выбранной вершины
        Подсвечивает посещаемые вершины и рёбра
        :raises Exception: При ошибке выполнения алгоритма
        """
        try:
            start_idx = self.graph_manager.vertices.index(self.start_vertex)
            visited = [False] * len(self.graph_manager.vertices)
            queue = deque([start_idx])
            visited[start_idx] = True

            adj_list = self.graph_manager.get_adjacency_list()

            while queue and self.is_running:
                current = queue.popleft()
                current_vertex = self.graph_manager.vertices[current]

                current_vertex.set_color("yellow")
                self.update_data_structure_display(list(queue), "Очередь BFS")
                self.animate_step()

                for neighbor, _ in adj_list[current]:
                    if not visited[neighbor]:
                        visited[neighbor] = True
                        queue.append(neighbor)

                        edge = self.find_edge(current, neighbor)
                        if edge:
                            edge.set_color("blue", 3)
                        self.graph_manager.vertices[neighbor].set_color("orange")
                        self.animate_step()

                current_vertex.set_color("lightblue")

            if self.is_running:
                messagebox.showinfo(
                    "BFS завершен", f"Посещено вершин: {sum(visited)}", parent=self.root
                )

        except Exception as e:
            messagebox.showerror(
                "Ошибка", f"Ошибка при выполнении BFS: {str(e)}", parent=self.root
            )
        finally:
            self.is_running = False

    def run_dfs(self):
        """
        Выполняет алгоритм DFS (поиск в глубину) итеративным способом

        Алгоритм обходит граф в глубину, начиная с выбранной вершины
        Подсвечивает посещаемые вершины и рёбра
        :raises Exception: При ошибке выполнения алгоритма
        """
        try:
            start_idx = self.graph_manager.vertices.index(self.start_vertex)
            visited = [False] * len(self.graph_manager.vertices)
            stack = [start_idx]

            adj_list = self.graph_manager.get_adjacency_list()

            while stack and self.is_running:
                current = stack.pop()

                if not visited[current]:
                    visited[current] = True
                    current_vertex = self.graph_manager.vertices[current]

                    current_vertex.set_color("yellow")
                    self.update_data_structure_display(stack, "Стек DFS")
                    self.animate_step()

                    for neighbor, _ in reversed(adj_list[current]):
                        if not visited[neighbor]:
                            stack.append(neighbor)

                            edge = self.find_edge(current, neighbor)
                            if edge:
                                edge.set_color("blue", 3)
                            self.animate_step(100)

                    current_vertex.set_color("lightblue")

            if self.is_running:
                messagebox.showinfo(
                    "DFS завершен", f"Посещено вершин: {sum(visited)}", parent=self.root
                )

        except Exception as e:
            messagebox.showerror(
                "Ошибка", f"Ошибка при выполнении DFS: {str(e)}", parent=self.root
            )
        finally:
            self.is_running = False

    def run_dijkstra(self):
        """
        Выполняет алгоритм Дейкстры для поиска кратчайшего пути

        Алгоритм находит кратчайший путь между начальной и конечной вершинами
        во взвешенном графе. Визуализирует процесс и найденный путь
        :raises Exception: При ошибке выполнения алгоритма
        """
        try:
            start_idx = self.graph_manager.vertices.index(self.start_vertex)
            end_idx = self.graph_manager.vertices.index(self.end_vertex)

            n = len(self.graph_manager.vertices)
            dist = [float("inf")] * n
            prev = [-1] * n
            dist[start_idx] = 0

            pq = [(0, start_idx)]

            while pq and self.is_running:
                current_dist, current = heapq.heappop(pq)
                current_vertex = self.graph_manager.vertices[current]

                if current_dist > dist[current]:
                    continue

                current_vertex.set_color("yellow")
                self.update_data_structure_display(pq, "Очередь с приоритетом")
                self.animate_step()

                for edge in current_vertex.edges:
                    neighbor = self.graph_manager.vertices.index(
                        edge.v2 if edge.v1 == current_vertex else edge.v1
                    )

                    if self.graph_manager.directed and edge.v1 != current_vertex:
                        continue

                    new_dist = current_dist + edge.weight

                    if new_dist < dist[neighbor]:
                        dist[neighbor] = new_dist
                        prev[neighbor] = current
                        heapq.heappush(pq, (new_dist, neighbor))

                        edge.set_color("orange", 3)
                        self.animate_step(200)

                current_vertex.set_color("lightblue")

            if self.is_running and dist[end_idx] != float("inf"):
                path = []
                current = end_idx
                while current != -1:
                    path.append(current)
                    current = prev[current]
                path.reverse()

                for i in range(len(path) - 1):
                    u_idx, v_idx = path[i], path[i + 1]
                    edge = self.find_edge(u_idx, v_idx)
                    if edge:
                        edge.set_color("green", 4)
                    self.graph_manager.vertices[u_idx].set_color("purple")
                    self.animate_step(300)

                self.graph_manager.vertices[end_idx].set_color("purple")

                messagebox.showinfo(
                    "Дейкстра завершен",
                    f"Кратчайший путь: {dist[end_idx]}\n"
                    f"Путь: {' → '.join(map(str, path))}",
                    parent=self.root,
                )
            elif self.is_running:
                messagebox.showinfo(
                    "Дейкстра завершен", "Путь не найден", parent=self.root
                )

        except Exception as e:
            messagebox.showerror(
                "Ошибка", f"Ошибка при выполнении Дейкстры: {str(e)}", parent=self.root
            )
        finally:
            self.is_running = False

    def run_a_star(self):
        """
        Выполняет алгоритм A* для поиска пути с эвристикой

        Использует Манхэттенское расстояние в качестве эвристической функции
        Находит путь между начальной и конечной вершинами с учетом эвристики
        :raises Exception: При ошибке выполнения алгоритма
        """
        try:
            start_idx = self.graph_manager.vertices.index(self.start_vertex)
            end_idx = self.graph_manager.vertices.index(self.end_vertex)

            def manhattan_distance(u_idx: int, v_idx: int) -> float:
                u_vertex = self.graph_manager.vertices[u_idx]
                v_vertex = self.graph_manager.vertices[v_idx]
                return abs(u_vertex.x - v_vertex.x) + abs(u_vertex.y - v_vertex.y)

            n = len(self.graph_manager.vertices)
            g_score = [float("inf")] * n
            f_score = [float("inf")] * n
            g_score[start_idx] = 0
            f_score[start_idx] = manhattan_distance(start_idx, end_idx)

            open_set = [(f_score[start_idx], start_idx)]
            came_from = [-1] * n

            while open_set and self.is_running:
                _, current = heapq.heappop(open_set)
                current_vertex = self.graph_manager.vertices[current]

                if current == end_idx:
                    break

                current_vertex.set_color("yellow")
                self.update_data_structure_display(open_set, "Открытый набор (A*)")
                self.animate_step()

                for edge in current_vertex.edges:
                    neighbor = self.graph_manager.vertices.index(
                        edge.v2 if edge.v1 == current_vertex else edge.v1
                    )

                    if self.graph_manager.directed and edge.v1 != current_vertex:
                        continue

                    tentative_g_score = g_score[current] + edge.weight

                    if tentative_g_score < g_score[neighbor]:
                        came_from[neighbor] = current
                        g_score[neighbor] = tentative_g_score
                        f_score[neighbor] = tentative_g_score + manhattan_distance(
                            neighbor, end_idx
                        )

                        if not any(neighbor == item[1] for item in open_set):
                            heapq.heappush(open_set, (f_score[neighbor], neighbor))

                        edge.set_color("orange", 3)
                        self.animate_step(200)

                current_vertex.set_color("lightblue")

            if self.is_running and came_from[end_idx] != -1:
                path = []
                current = end_idx
                while current != -1:
                    path.append(current)
                    current = came_from[current]
                path.reverse()

                for i in range(len(path) - 1):
                    u_idx, v_idx = path[i], path[i + 1]
                    edge = self.find_edge(u_idx, v_idx)
                    if edge:
                        edge.set_color("green", 4)
                    self.graph_manager.vertices[u_idx].set_color("purple")
                    self.animate_step(300)

                self.graph_manager.vertices[end_idx].set_color("purple")

                messagebox.showinfo(
                    "A* завершен",
                    f"Длина пути: {g_score[end_idx]}\n"
                    f"Путь: {' → '.join(map(str, path))}",
                    parent=self.root,
                )
            elif self.is_running:
                messagebox.showinfo("A* завершен", "Путь не найден", parent=self.root)

        except Exception as e:
            messagebox.showerror(
                "Ошибка", f"Ошибка при выполнении A*: {str(e)}", parent=self.root
            )
        finally:
            self.is_running = False

    def run_floyd_warshall(self):
        """
        Выполняет алгоритм Флойда-Уоршелла для всех пар вершин

        Находит кратчайшие пути между всеми парами вершин графа
        Визуализирует процесс построения матрицы расстояний
        :raises Exception: При ошибке выполнения алгоритма
        """
        try:
            n = len(self.graph_manager.vertices)

            dist = [[float("inf")] * n for _ in range(n)]
            for i in range(n):
                dist[i][i] = 0

            for edge in self.graph_manager.edges:
                u = self.graph_manager.vertices.index(edge.v1)
                v = self.graph_manager.vertices.index(edge.v2)
                dist[u][v] = edge.weight
                if not self.graph_manager.directed:
                    dist[v][u] = edge.weight

            for i in range(n):
                for j in range(n):
                    if dist[i][j] != float("inf") and i != j:
                        edge = self.find_edge(i, j)
                        if edge:
                            edge.set_color("gray", 2)

            self.animate_step(1000)

            for k in range(n):
                if not self.is_running:
                    break

                self.graph_manager.vertices[k].set_color("yellow")
                self.update_data_structure_display(
                    f"Промежуточная вершина: {k}\nШаг {k + 1}/{n}", "Флойд-Уоршелл"
                )
                self.animate_step(500)

                for i in range(n):
                    for j in range(n):
                        if dist[i][k] + dist[k][j] < dist[i][j]:
                            dist[i][j] = dist[i][k] + dist[k][j]

                            if i != j:
                                edge = self.find_edge(i, j)
                                if edge:
                                    edge.set_color("orange", 3)
                                    self.animate_step(50)

                self.graph_manager.vertices[k].set_color("lightblue")

            if self.is_running:
                result_text = "Матрица кратчайших расстояний:\n"
                for i in range(min(n, 10)):
                    row = " ".join(
                        f"{dist[i][j]:3}" if dist[i][j] != float("inf") else "INF"
                        for j in range(min(n, 10))
                    )
                    result_text += f"{i}: {row}\n"

                if n > 10:
                    result_text += "...\n"

                messagebox.showinfo(
                    "Флойд-Уоршелл завершен", result_text, parent=self.root
                )

        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                f"Ошибка при выполнении Флойд-Уоршелла: {str(e)}",
                parent=self.root,
            )
        finally:
            self.is_running = False

    def run_prim(self):
        """
        Выполняет алгоритм Прима для построения минимального остовного дерева

        Строит минимальное остовное дерево графа, начиная с выбранной вершины
        Визуализирует процесс добавления рёбер в дерево
        :raises Exception: При ошибке выполнения алгоритма
        """
        try:
            start_idx = self.graph_manager.vertices.index(self.start_vertex)
            n = len(self.graph_manager.vertices)

            visited = [False] * n
            min_edge = [float("inf")] * n
            min_edge[start_idx] = 0
            parent = [-1] * n

            pq = [(0, start_idx)]
            mst_edges = []

            while pq and self.is_running:
                weight, u = heapq.heappop(pq)

                if visited[u]:
                    continue

                visited[u] = True
                self.graph_manager.vertices[u].set_color("yellow")
                self.update_data_structure_display(pq, "Очередь Прима")
                self.animate_step()

                if parent[u] != -1:
                    edge = self.find_edge(parent[u], u)
                    if edge:
                        edge.set_color("green", 4)
                        mst_edges.append(edge)
                        self.animate_step(300)

                for edge in self.graph_manager.vertices[u].edges:
                    v = self.graph_manager.vertices.index(
                        edge.v2
                        if edge.v1 == self.graph_manager.vertices[u]
                        else edge.v1
                    )

                    if (
                        self.graph_manager.directed
                        and edge.v1 != self.graph_manager.vertices[u]
                    ):
                        continue

                    if not visited[v] and edge.weight < min_edge[v]:
                        min_edge[v] = edge.weight
                        parent[v] = u
                        heapq.heappush(pq, (edge.weight, v))

                        edge.set_color("orange", 3)
                        self.animate_step(200)
                        edge.set_color("black", 2)

                self._reset_vertex_color(u)

            if self.is_running:
                total_weight = sum(edge.weight for edge in mst_edges)
                messagebox.showinfo(
                    "Прима завершен",
                    f"Минимальное остовное дерево построено\n"
                    f"Вес MST: {total_weight}\n"
                    f"Ребер в MST: {len(mst_edges)}",
                    parent=self.root,
                )

        except Exception as e:
            messagebox.showerror(
                "Ошибка", f"Ошибка при выполнении Прима: {str(e)}", parent=self.root
            )
        finally:
            self.is_running = False

    def run_kruskal(self):
        """
        Выполняет алгоритм Крускала для построения минимального остовного дерева

        Строит минимальное остовное дерево путём сортировки рёбер и добавления их в порядке возрастания веса
        Использует систему непересекающихся множеств для проверки циклов
        :raises Exception: При ошибке выполнения алгоритма
        """
        try:
            n = len(self.graph_manager.vertices)

            parent = list(range(n))
            rank = [0] * n

            def find(x):
                if parent[x] != x:
                    parent[x] = find(parent[x])
                return parent[x]

            def union(x, y):
                root_x = find(x)
                root_y = find(y)
                if root_x != root_y:
                    if rank[root_x] < rank[root_y]:
                        parent[root_x] = root_y
                    elif rank[root_x] > rank[root_y]:
                        parent[root_y] = root_x
                    else:
                        parent[root_y] = root_x
                        rank[root_x] += 1
                    return True
                return False

            edges_list = []
            for edge in self.graph_manager.edges:
                u_idx = self.graph_manager.vertices.index(edge.v1)
                v_idx = self.graph_manager.vertices.index(edge.v2)
                edges_list.append((edge.weight, u_idx, v_idx, edge))

            edges_list.sort()

            mst_edges = []
            mst_weight = 0

            for weight, u_idx, v_idx, edge in edges_list:
                if not self.is_running:
                    break

                edge.set_color("yellow", 3)
                self.graph_manager.vertices[u_idx].set_color("orange")
                self.graph_manager.vertices[v_idx].set_color("orange")

                self.update_data_structure_display(
                    f"Ребро: {u_idx}-{v_idx}, вес: {weight}\n"
                    f"Множества: {[find(i) for i in range(n)]}",
                    "Крускал",
                )
                self.animate_step(500)

                if union(u_idx, v_idx):
                    edge.set_color("green", 4)
                    mst_edges.append(edge)
                    mst_weight += weight
                    self.animate_step(300)
                else:
                    edge.set_color("red", 3)
                    self.animate_step(300)
                    edge.set_color("black", 2)

                self._reset_vertex_color(u_idx)
                self._reset_vertex_color(v_idx)

            if self.is_running:
                messagebox.showinfo(
                    "Крускал завершен",
                    f"Минимальное остовное дерево построено\n"
                    f"Вес MST: {mst_weight}\n"
                    f"Ребер в MST: {len(mst_edges)}",
                    parent=self.root,
                )

        except Exception as e:
            messagebox.showerror(
                "Ошибка", f"Ошибка при выполнении Крускала: {str(e)}", parent=self.root
            )
        finally:
            self.is_running = False

    def find_edge(self, u_idx: int, v_idx: int) -> Optional[Edge]:
        """
        Находит ребро между двумя вершинами по их индексам

        :param u_idx: Индекс первой вершины
        :type u_idx: int
        :param v_idx: Индекс второй вершины
        :type v_idx: int
        :return: Найденное ребро или None, если ребро не существует
        :rtype: Edge или None
        """
        try:
            u = self.graph_manager.vertices[u_idx]
            v = self.graph_manager.vertices[v_idx]

            for edge in self.graph_manager.edges:
                if (edge.v1 == u and edge.v2 == v) or (
                    not self.graph_manager.directed and edge.v2 == u and edge.v1 == v
                ):
                    return edge
            return None
        finally:
            return None
