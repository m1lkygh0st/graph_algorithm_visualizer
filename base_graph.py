import json
import math
import random
import time
import tkinter as tk
from tkinter import simpledialog, messagebox, filedialog
from typing import List, Dict, Any, Tuple


class Vertex:
    """
    Класс для представления вершины графа
    Отображает вершину на холсте Tkinter с возможностью изменения цвета,
    перемещения и установки индекса
    """

    def __init__(self, canvas, x, y, radius=20, color="lightblue"):
        """
        Инициализация вершины

        :param canvas: Холст Tkinter для отрисовки
        :type canvas: tk.Canvas
        :param x: Координата X центра вершины
        :type x: int или float
        :param y: Координата Y центра вершины
        :type y: int или float
        :param radius: Радиус вершины
        :type radius: int
        :param color: Цвет заливки вершины
        :type color: str
        """
        self.canvas = canvas
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.id = canvas.create_oval(
            x - radius, y - radius, x + radius, y + radius, fill=color
        )
        self.text_id = canvas.create_text(
            x, y, text="", fill="black", font=("Arial", 10, "bold")
        )
        self.edges = []
        self.index = None

    def add_edge(self, edge):
        """
        Добавляет ребро к списку рёбер вершины

        :param edge: Ребро для добавления
        :type edge: Edge
        """
        self.edges.append(edge)

    def set_index(self, index):
        """
        Устанавливает индекс вершины для отображения

        :param index: Числовой индекс вершины
        :type index: int
        """
        self.index = index
        self.canvas.itemconfig(self.text_id, text=str(index))

    def set_color(self, color):
        """
        Изменяет цвет вершины

        :param color: Новый цвет вершины
        :type color: str
        """
        self.color = color
        self.canvas.itemconfig(self.id, fill=color)

    def reset_color(self):
        """
        Сбрасывает цвет вершины к исходному значению

        Возвращает вершину к цвету lightblue
        """
        self.canvas.itemconfig(self.id, fill="lightblue")


class Edge:
    """
    Класс для представления ребра графа

    Отображает ребро между двумя вершинами на холсте Tkinter
    Поддерживает направленные и ненаправленные рёбра
    """

    def __init__(self, canvas, v1, v2, weight=1, directed=False):
        """
        Инициализация ребра

        :param canvas: Холст Tkinter для отрисовки
        :type canvas: tk.Canvas
        :param v1: Первая вершина ребра
        :type v1: Vertex
        :param v2: Вторая вершина ребра
        :type v2: Vertex
        :param weight: Вес ребра
        :type weight: int
        :param directed: Направленность ребра
        :type directed: bool
        """
        self.canvas = canvas
        self.v1 = v1
        self.v2 = v2
        self.weight = weight
        self.directed = directed
        self.id = canvas.create_line(v1.x, v1.y, v2.x, v2.y, width=2, fill="black")
        self.text_id = canvas.create_text(
            (v1.x + v2.x) / 2,
            (v1.y + v2.y) / 2,
            text=str(weight),
            fill="red",
            font=("Arial", 10, "bold"),
        )
        self.arrow = None
        if directed:
            self.create_arrow()

    def create_arrow(self):
        """
        Создаёт стрелку на ребре для ориентированного графа
        Вычисляет позицию стрелки на основе координат вершин
        """
        dx = self.v2.x - self.v1.x
        dy = self.v2.y - self.v1.y
        length = math.sqrt(dx * dx + dy * dy)

        if length == 0:
            return

        dx = dx / length
        dy = dy / length

        arrow_length = 15
        arrow_x = self.v2.x - dx * (self.v2.radius + arrow_length)
        arrow_y = self.v2.y - dy * (self.v2.radius + arrow_length)

        perp_dx = -dy
        perp_dy = dx

        arrow_size = 8
        point1 = (arrow_x, arrow_y)
        point2 = (
            arrow_x - dx * arrow_length + perp_dx * arrow_size / 2,
            arrow_y - dy * arrow_length + perp_dy * arrow_size / 2,
        )
        point3 = (
            arrow_x - dx * arrow_length - perp_dx * arrow_size / 2,
            arrow_y - dy * arrow_length - perp_dy * arrow_size / 2,
        )

        self.arrow = self.canvas.create_polygon(
            point1[0],
            point1[1],
            point2[0],
            point2[1],
            point3[0],
            point3[1],
            fill="black",
        )

    def delete_arrow(self):
        """
        Удаляет стрелку ориентированного ребра
        """
        if self.arrow:
            self.canvas.delete(self.arrow)
            self.arrow = None

    def update(self):
        """
        Обновляет координаты ребра при перемещении вершин
        Перерисовывает линию и текст веса, обновляет стрелку для ориентированных рёбер
        """
        self.canvas.coords(self.id, self.v1.x, self.v1.y, self.v2.x, self.v2.y)
        self.canvas.coords(
            self.text_id, (self.v1.x + self.v2.x) / 2, (self.v1.y + self.v2.y) / 2
        )

        if self.directed:
            if self.arrow:
                self.delete_arrow()
            self.create_arrow()
        elif self.arrow:
            self.delete_arrow()

    def update_weight(self, new_weight):
        """
        Обновляет вес ребра

        :param new_weight: Новый вес ребра
        :type new_weight: int
        """
        self.weight = new_weight
        self.canvas.itemconfig(self.text_id, text=str(new_weight))

    def set_color(self, color, width=2):
        """
        Изменяет цвет и ширину ребра

        :param color: Новый цвет линии
        :type color: str
        :param width: Новая ширина линии
        :type width: int
        """
        self.canvas.itemconfig(self.id, fill=color, width=width)

    def reset_color(self):
        """
        Сбрасывает цвет ребра к исходным значениям
        Возвращает цвет линии к black и ширину к 2
        """
        self.canvas.itemconfig(self.id, fill="black", width=2)


class GraphManager:
    """
    Менеджер графа для создания, редактирования и визуализации графов
    Предоставляет интерфейс для работы с вершинами и рёбрами,
    поддерживает различные операции с графами
    """

    def __init__(self, parent_container: tk.Frame):
        """
        Инициализация менеджера графа

        :param parent_container: Родительский контейнер для размещения холста
        :type parent_container: tk.Frame
        """
        self.container = parent_container
        self.canvas = tk.Canvas(self.container, width=780, height=580, bg="white")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.vertices = []
        self.edges = []
        self.mode = "vertex"
        self.temp_vertex = None
        self.directed = False
        self.drag_data = {"item": None, "x": 0, "y": 0}
        self.last_right_click_time = 0
        self.double_click_threshold = 0.3

        self.graph_type_var = None
        self.graph_type_menu = None
        self.vertex_slider = None
        self.min_weight_entry = None
        self.max_weight_entry = None
        self.toggle_directed_button = None

        self.add_control_panel()

        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", self.on_right_click)

    def add_control_panel(self):
        """
        Добавляет компактную панель управления графом
        Создает интерфейс с кнопками управления, настройками генерации и подсказками
        """
        panel = tk.Frame(self.container, bg="lightgray", height=110)
        panel.pack(side=tk.BOTTOM, fill=tk.X, pady=2)
        panel.pack_propagate(False)

        top_row = tk.Frame(panel, bg="lightgray")
        top_row.pack(fill=tk.X, pady=2)

        operations = [
            ("Вершина", self.set_vertex_mode),
            ("Ребро", self.set_edge_mode),
            ("Удалить", self.set_delete_mode),
            ("Очистить", self.clear_graph),
        ]

        for text, command in operations:
            btn = tk.Button(top_row, text=text, command=command, width=8, height=1)
            btn.pack(side=tk.LEFT, padx=2)

        tk.Label(top_row, text="|", bg="lightgray").pack(side=tk.LEFT, padx=5)

        self.toggle_directed_button = tk.Button(
            top_row, text="Неориент.", command=self.toggle_directed, width=8, height=1
        )
        self.toggle_directed_button.pack(side=tk.LEFT, padx=2)

        tk.Label(top_row, text="|", bg="lightgray").pack(side=tk.LEFT, padx=5)

        tk.Button(
            top_row, text="Сохранить", command=self.save_to_json, width=8, height=1
        ).pack(side=tk.LEFT, padx=2)
        tk.Button(
            top_row, text="Загрузить", command=self.load_from_json, width=8, height=1
        ).pack(side=tk.LEFT, padx=2)
        tk.Button(
            top_row, text="Экспорт", command=self.export_to_text, width=8, height=1
        ).pack(side=tk.LEFT, padx=2)

        middle_row = tk.Frame(panel, bg="lightgray")
        middle_row.pack(fill=tk.X, pady=2)

        tk.Label(middle_row, text="Тип:", bg="lightgray").pack(side=tk.LEFT, padx=2)
        self.graph_type_var = tk.StringVar(value="K5")
        graph_types = ["K5", "Дерево", "Цикл", "Двудольн.", "Случ."]
        self.graph_type_menu = tk.OptionMenu(
            middle_row, self.graph_type_var, *graph_types
        )
        self.graph_type_menu.config(width=8)
        self.graph_type_menu.pack(side=tk.LEFT, padx=2)

        tk.Label(middle_row, text="Вершин:", bg="lightgray").pack(side=tk.LEFT, padx=2)
        self.vertex_slider = tk.Scale(
            middle_row,
            from_=5,
            to=15,
            orient=tk.HORIZONTAL,
            length=80,
            showvalue=True,
            bg="lightgray",
        )
        self.vertex_slider.set(5)
        self.vertex_slider.pack(side=tk.LEFT, padx=2)

        tk.Label(middle_row, text="Вес от:", bg="lightgray").pack(side=tk.LEFT, padx=2)
        self.min_weight_entry = tk.Entry(middle_row, width=3)
        self.min_weight_entry.insert(0, "1")
        self.min_weight_entry.pack(side=tk.LEFT, padx=2)

        tk.Label(middle_row, text="до:", bg="lightgray").pack(side=tk.LEFT, padx=2)
        self.max_weight_entry = tk.Entry(middle_row, width=3)
        self.max_weight_entry.insert(0, "10")
        self.max_weight_entry.pack(side=tk.LEFT, padx=2)

        tk.Button(
            middle_row,
            text="Сгенерировать",
            command=self.generate_graph,
            width=12,
            height=1,
        ).pack(side=tk.LEFT, padx=10)

        bottom_row = tk.Frame(panel, bg="lightgray")
        bottom_row.pack(fill=tk.X, pady=2)

        help_text = "Подсказка: V-вершины, E-рёбра, D-удаление, ПКМ×2-вес ребра"
        tk.Label(
            bottom_row, text=help_text, bg="lightgray", font=("Arial", 8), fg="gray"
        ).pack()

    def get_random_weight(self) -> int:
        """
        Генерирует случайный вес ребра в заданном диапазоне

        :return: Случайный вес ребра
        :rtype: int
        :raises ValueError: Если введены некорректные значения минимального или максимального веса
        """
        try:
            min_weight = int(self.min_weight_entry.get())
            max_weight = int(self.max_weight_entry.get())
            return random.randint(min_weight, max_weight)
        except ValueError:
            return 1

    def set_vertex_mode(self):
        """
        Устанавливает режим добавления вершин
        После установки этого режима клики на холсте создают новые вершины
        """
        self.mode = "vertex"
        self.temp_vertex = None

    def set_edge_mode(self):
        """
        Устанавливает режим добавления рёбер
        В этом режиме пользователь может соединять две вершины ребром
        """
        self.mode = "edge"
        self.temp_vertex = None

    def set_delete_mode(self):
        """
        Устанавливает режим удаления элементов
        В этом режиме клики по вершинам или рёбрам удаляют их
        """
        self.mode = "delete"
        self.temp_vertex = None

    def toggle_directed(self):
        """
        Переключает ориентацию графа между направленным и ненаправленным
        Обновляет все существующие рёбра и изменяет текст кнопки
        """
        self.directed = not self.directed
        for edge in self.edges:
            edge.directed = self.directed
            edge.update()

        if self.directed:
            self.toggle_directed_button.config(text="Граф: Ориентированный")
        else:
            self.toggle_directed_button.config(text="Граф: Неориентированный")

        message = (
            "Граф стал ориентированным."
            if self.directed
            else "Граф стал неориентированным."
        )
        messagebox.showinfo("Смена ориентации", message)

    def on_click(self, event):
        """
        Обрабатывает клик левой кнопкой мыши на холсте

        Выполняет различные действия в зависимости от текущего режима
        :param event: Событие мыши
        :type event: tk.Event
        """
        x, y = event.x, event.y
        if self.mode == "vertex":
            vertex = Vertex(self.canvas, x, y)
            vertex.set_index(len(self.vertices))
            self.vertices.append(vertex)
        elif self.mode == "edge":
            clicked_vertex = self.find_vertex(x, y)
            if clicked_vertex:
                if self.temp_vertex is None:
                    self.temp_vertex = clicked_vertex
                else:
                    weight = simpledialog.askinteger(
                        "Вес ребра", "Введите вес ребра:", initialvalue=1
                    )
                    if weight is not None:
                        edge = Edge(
                            self.canvas,
                            self.temp_vertex,
                            clicked_vertex,
                            weight=weight,
                            directed=self.directed,
                        )
                        self.edges.append(edge)
                        self.temp_vertex.add_edge(edge)
                        clicked_vertex.add_edge(edge)
                        self.temp_vertex = None
        elif self.mode == "delete":
            clicked_vertex = self.find_vertex(x, y)
            if clicked_vertex:
                self.delete_vertex(clicked_vertex)
            else:
                clicked_edge = self.find_edge(x, y)
                if clicked_edge:
                    self.delete_edge(clicked_edge)
        else:
            clicked_vertex = self.find_vertex(x, y)
            if clicked_vertex:
                self.drag_data["item"] = clicked_vertex
                self.drag_data["x"] = x
                self.drag_data["y"] = y

    def on_right_click(self, event):
        """
        Обрабатывает клик правой кнопкой мыши на холсте
        Определяет двойной клик для изменения веса рёбер

        :param event: Событие мыши
        :type event: tk.Event
        """
        current_time = time.time()
        x, y = event.x, event.y

        if current_time - self.last_right_click_time < self.double_click_threshold:
            clicked_edge = self.find_edge(x, y)
            if clicked_edge:
                self.change_edge_weight(clicked_edge)

        self.last_right_click_time = current_time

    def change_edge_weight(self, edge):
        """
        Открывает диалог для изменения веса выбранного ребра

        :param edge: Ребро для изменения веса
        :type edge: Edge
        """
        new_weight = simpledialog.askinteger(
            "Изменение веса ребра",
            f"Текущий вес: {edge.weight}\nВведите новый вес:",
            initialvalue=edge.weight,
            minvalue=1,
            maxvalue=1000,
        )

        if new_weight is not None and new_weight != edge.weight:
            edge.update_weight(new_weight)

    def on_drag(self, event):
        """
        Обрабатывает перетаскивание вершин
        Обновляет координаты вершины и всех связанных рёбер

        :param event: Событие перетаскивания
        :type event: tk.Event
        """
        item = self.drag_data["item"]
        if item is not None and isinstance(item, Vertex):
            dx = event.x - self.drag_data["x"]
            dy = event.y - self.drag_data["y"]
            self.canvas.move(item.id, dx, dy)
            self.canvas.move(item.text_id, dx, dy)
            item.x += dx
            item.y += dy
            for edge in item.edges:
                edge.update()
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y

    def on_release(self, event):
        """
        Обрабатывает завершение перетаскивания

        :param event: Событие отпускания кнопки мыши
        :type event: tk.Event
        """
        self.drag_data["item"] = None

    def find_vertex(self, x, y):
        """
        Находит вершину по координатам на холсте

        :param x: Координата X точки
        :type x: int
        :param y: Координата Y точки
        :type y: int
        :return: Найденная вершина или None
        :rtype: Vertex или None
        """
        for vertex in self.vertices:
            if (vertex.x - x) ** 2 + (vertex.y - y) ** 2 <= vertex.radius**2:
                return vertex
        return None

    def find_edge(self, x, y):
        """
        Находит ребро по координатам на холсте
        Использует геометрические вычисления для определения близости точки к линии

        :param x: Координата X точки
        :type x: int
        :param y: Координата Y точки
        :type y: int
        :return: Найденное ребро или None
        :rtype: Edge или None
        """
        for edge in self.edges:
            v1 = edge.v1
            v2 = edge.v2
            A = x - v1.x
            B = y - v1.y
            C = v2.x - v1.x
            D = v2.y - v1.y

            dot = A * C + B * D
            len_sq = C * C + D * D
            param = -1
            if len_sq != 0:
                param = dot / len_sq

            if param < 0:
                xx = v1.x
                yy = v1.y
            elif param > 1:
                xx = v2.x
                yy = v2.y
            else:
                xx = v1.x + param * C
                yy = v1.y + param * D

            dx = x - xx
            dy = y - yy
            dist = math.sqrt(dx * dx + dy * dy)

            if dist < 10:
                return edge
        return None

    def delete_vertex(self, vertex: Vertex):
        """
        Удаляет вершину и все связанные с ней рёбра

        :param vertex: Вершина для удаления
        :type vertex: Vertex
        """
        edges_to_remove = vertex.edges.copy()
        for edge in edges_to_remove:
            self.delete_edge(edge)

        self.canvas.delete(vertex.id)
        self.canvas.delete(vertex.text_id)
        self.vertices.remove(vertex)

        for i, v in enumerate(self.vertices):
            v.set_index(i)

    def delete_edge(self, edge: Edge):
        """
        Удаляет ребро из графа

        :param edge: Ребро для удаления
        :type edge: Edge
        """
        self.canvas.delete(edge.id)
        self.canvas.delete(edge.text_id)
        if edge.arrow:
            edge.delete_arrow()

        if edge in edge.v1.edges:
            edge.v1.edges.remove(edge)
        if edge in edge.v2.edges:
            edge.v2.edges.remove(edge)

        self.edges.remove(edge)

    def clear_graph(self):
        """
        Полностью очищает граф
        Удаляет все вершины и рёбра с холста
        """
        for vertex in self.vertices:
            self.canvas.delete(vertex.id)
            self.canvas.delete(vertex.text_id)
        for edge in self.edges:
            self.canvas.delete(edge.id)
            self.canvas.delete(edge.text_id)
            if edge.arrow:
                edge.delete_arrow()
        self.vertices.clear()
        self.edges.clear()

    def generate_graph(self):
        """
        Генерирует граф на основе выбранного шаблона
        Использует текущие настройки типа графа и количества вершин
        """
        self.clear_graph()

        graph_type = self.graph_type_var.get()
        num_vertices = self.vertex_slider.get()

        if graph_type == "Полный граф K5":
            self.generate_complete_graph(num_vertices)
        elif graph_type == "Дерево":
            self.generate_tree(num_vertices)
        elif graph_type == "Цикл":
            self.generate_cycle(num_vertices)
        elif graph_type == "Двудольный граф":
            self.generate_bipartite_graph(num_vertices)
        elif graph_type == "Случайный граф":
            self.generate_random_graph(num_vertices)

    def generate_complete_graph(self, num_vertices: int):
        """
        Генерирует полный граф
        Создаёт граф, где каждая вершина соединена со всеми остальными вершинами

        :param num_vertices: Количество вершин
        :type num_vertices: int
        """
        for i in range(num_vertices):
            vertex = Vertex(
                self.canvas, random.randint(50, 750), random.randint(50, 550)
            )
            vertex.set_index(i)
            self.vertices.append(vertex)

        for i in range(num_vertices):
            for j in range(i + 1, num_vertices):
                weight = self.get_random_weight()
                edge = Edge(
                    self.canvas,
                    self.vertices[i],
                    self.vertices[j],
                    weight=weight,
                    directed=self.directed,
                )
                self.edges.append(edge)
                self.vertices[i].add_edge(edge)
                self.vertices[j].add_edge(edge)

    def generate_tree(self, num_vertices: int):
        """
        Генерирует дерево
        Создаёт связный ациклический граф

        :param num_vertices: Количество вершин
        :type num_vertices: int
        """
        if num_vertices < 2:
            return

        for i in range(num_vertices):
            vertex = Vertex(
                self.canvas, random.randint(50, 750), random.randint(50, 550)
            )
            vertex.set_index(i)
            self.vertices.append(vertex)

        for i in range(1, num_vertices):
            parent = random.randint(0, i - 1)
            weight = self.get_random_weight()
            edge = Edge(
                self.canvas,
                self.vertices[parent],
                self.vertices[i],
                weight=weight,
                directed=self.directed,
            )
            self.edges.append(edge)
            self.vertices[parent].add_edge(edge)
            self.vertices[i].add_edge(edge)

    def generate_cycle(self, num_vertices: int):
        """
        Генерирует циклический граф
        Создаёт граф, где вершины образуют замкнутый цикл

        :param num_vertices: Количество вершин (минимум 3)
        :type num_vertices: int
        """
        if num_vertices < 3:
            return

        for i in range(num_vertices):
            vertex = Vertex(
                self.canvas, random.randint(50, 750), random.randint(50, 550)
            )
            vertex.set_index(i)
            self.vertices.append(vertex)

        for i in range(num_vertices):
            next_vertex = self.vertices[(i + 1) % num_vertices]
            weight = self.get_random_weight()
            edge = Edge(
                self.canvas,
                self.vertices[i],
                next_vertex,
                weight=weight,
                directed=self.directed,
            )
            self.edges.append(edge)
            self.vertices[i].add_edge(edge)
            next_vertex.add_edge(edge)

    def generate_bipartite_graph(self, num_vertices: int):
        """
        Генерирует двудольный граф
        Создаёт граф, где вершины разделены на две группы без рёбер внутри групп

        :param num_vertices: Количество вершин
        :type num_vertices: int
        """
        if num_vertices < 2:
            return

        half = int(num_vertices // 2)
        group1 = []
        group2 = []

        for i in range(half):
            vertex = Vertex(
                self.canvas, random.randint(50, 400), random.randint(50, 550)
            )
            vertex.set_index(i)
            group1.append(vertex)
            self.vertices.append(vertex)

        for i in range(half, num_vertices):
            vertex = Vertex(
                self.canvas, random.randint(450, 750), random.randint(50, 550)
            )
            vertex.set_index(i)
            group2.append(vertex)
            self.vertices.append(vertex)

        for v1 in group1:
            for v2 in group2:
                if random.random() < 0.5:
                    weight = self.get_random_weight()
                    edge = Edge(
                        self.canvas, v1, v2, weight=weight, directed=self.directed
                    )
                    self.edges.append(edge)
                    v1.add_edge(edge)
                    v2.add_edge(edge)

    def generate_random_graph(self, num_vertices: int):
        """
        Генерирует случайный граф
        Создаёт граф со случайными соединениями между вершинами

        :param num_vertices: Количество вершин
        :type num_vertices: int
        """
        for i in range(num_vertices):
            vertex = Vertex(
                self.canvas, random.randint(50, 750), random.randint(50, 550)
            )
            vertex.set_index(i)
            self.vertices.append(vertex)

        for i in range(num_vertices):
            for j in range(i + 1, num_vertices):
                if random.random() < 0.3:
                    weight = self.get_random_weight()
                    edge = Edge(
                        self.canvas,
                        self.vertices[i],
                        self.vertices[j],
                        weight=weight,
                        directed=self.directed,
                    )
                    self.edges.append(edge)
                    self.vertices[i].add_edge(edge)
                    self.vertices[j].add_edge(edge)

    def save_to_json(self):
        """
        Сохраняет граф в JSON файл
        Запрашивает у пользователя имя файла и сохраняет текущий граф

        :raises Exception: При ошибке записи файла
        """
        if not self.vertices:
            messagebox.showwarning("Внимание", "Нечего сохранять: граф пуст.")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Сохранить граф как JSON",
        )

        if not filename:
            return

        try:
            data = self.get_graph_data()
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Успех", f"Граф сохранен в файл:\n{filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл:\n{str(e)}")

    def load_from_json(self):
        """
        Загружает граф из JSON файла
        Запрашивает у пользователя файл и восстанавливает граф из него

        :raises Exception: При ошибке чтения файла или некорректных данных
        """
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Загрузить граф из JSON",
        )

        if not filename:
            return

        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.clear_graph()
            self.directed = data["metadata"]["directed"]

            vertices_list = []
            for vertex_data in data["vertices"]:
                vertex = Vertex(
                    self.canvas,
                    vertex_data["x"],
                    vertex_data["y"],
                    radius=vertex_data.get("radius", 20),
                    color=vertex_data.get("color", "lightblue"),
                )
                vertex.set_index(vertex_data["id"])
                vertices_list.append(vertex)
                self.vertices.append(vertex)

            for edge_data in data["edges"]:
                v1 = vertices_list[edge_data["vertex1"]]
                v2 = vertices_list[edge_data["vertex2"]]

                edge = Edge(
                    self.canvas,
                    v1,
                    v2,
                    weight=edge_data["weight"],
                    directed=edge_data["directed"],
                )
                self.edges.append(edge)
                v1.add_edge(edge)
                v2.add_edge(edge)

            if self.directed:
                self.toggle_directed_button.config(text="Граф: Ориентированный")
            else:
                self.toggle_directed_button.config(text="Граф: Неориентированный")

            messagebox.showinfo("Успех", f"Граф загружен из файла:\n{filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{str(e)}")

    def export_to_text(self):
        """
        Экспортирует граф в текстовый формат
        Создаёт текстовый файл с матрицей смежности, списком рёбер и координатами вершин

        :raises Exception: При ошибке записи файла
        """
        if not self.vertices:
            messagebox.showwarning("Внимание", "Нечего экспортировать: граф пуст.")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Экспортировать граф в текстовый файл",
        )

        if not filename:
            return

        try:
            data = self.get_graph_data()
            n = len(data["vertices"])

            matrix = [[0] * n for _ in range(n)]
            for edge in data["edges"]:
                i = edge["vertex1"]
                j = edge["vertex2"]
                weight = edge["weight"]
                matrix[i][j] = weight
                if not edge["directed"]:
                    matrix[j][i] = weight

            with open(filename, "w", encoding="utf-8") as f:
                f.write("=" * 60 + "\n")
                f.write(f"ГРАФ (ориентированный: {self.directed})\n")
                f.write(f"Вершин: {n}, Рёбер: {len(data['edges'])}\n")
                f.write("=" * 60 + "\n\n")

                f.write("МАТРИЦА СМЕЖНОСТИ:\n")
                f.write("     " + " ".join(f"{i:3}" for i in range(n)) + "\n")
                f.write("    " + "-" * (4 * n) + "\n")

                for i in range(n):
                    f.write(f"{i:2} | ")
                    for j in range(n):
                        f.write(f"{matrix[i][j]:3}")
                    f.write("\n")
                f.write("\n")

                f.write("СПИСОК РЁБЕР:\n")
                if self.directed:
                    for edge in data["edges"]:
                        v1 = edge["vertex1"]
                        v2 = edge["vertex2"]
                        weight = edge["weight"]
                        f.write(f"  {v1} → {v2} (вес: {weight})\n")
                else:
                    edges_set = set()
                    for edge in data["edges"]:
                        v1, v2 = edge["vertex1"], edge["vertex2"]
                        weight = edge["weight"]
                        if (v2, v1) not in edges_set:
                            edges_set.add((v1, v2))
                            f.write(f"  {v1} — {v2} (вес: {weight})\n")

                f.write("\nВЕРШИНЫ (координаты):\n")
                for i, vertex in enumerate(data["vertices"]):
                    f.write(f"  {i}: ({vertex['x']}, {vertex['y']})\n")

            messagebox.showinfo("Успех", f"Граф экспортирован в файл:\n{filename}")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать:\n{str(e)}")

    def get_graph_data(self) -> Dict[str, Any]:
        """
        Получает данные графа в структурированном виде

        :return: Словарь с метаданными, списком вершин и рёбер
        :rtype: Dict[str, Any]
        """
        data = {
            "metadata": {
                "directed": self.directed,
                "vertex_count": len(self.vertices),
                "edge_count": len(self.edges),
                "created": time.strftime("%Y-%m-%d %H:%M:%S"),
                "description": "Граф, экспортированный из Graph Manager",
            },
            "vertices": [],
            "edges": [],
        }

        vertex_id_map = {}
        for i, vertex in enumerate(self.vertices):
            vertex_id_map[vertex] = i
            data["vertices"].append(
                {
                    "id": i,
                    "x": vertex.x,
                    "y": vertex.y,
                    "radius": vertex.radius,
                    "color": vertex.color,
                }
            )

        for edge in self.edges:
            v1_id = vertex_id_map[edge.v1]
            v2_id = vertex_id_map[edge.v2]
            data["edges"].append(
                {
                    "vertex1": v1_id,
                    "vertex2": v2_id,
                    "weight": edge.weight,
                    "directed": edge.directed,
                }
            )

        return data

    def reset_graph_colors(self):
        """
        Сбрасывает все цвета графа к исходным значениям
        Возвращает вершины к lightblue, а рёбра к black
        """
        for vertex in self.vertices:
            vertex.reset_color()
        for edge in self.edges:
            edge.reset_color()

    def get_adjacency_list(self) -> Dict[int, List[Tuple[int, int]]]:
        """
        Получает граф в виде списка смежности

        :return: Словарь, где ключи - индексы вершин, значения - списки соседей с весами
        :rtype: Dict[int, List[Tuple[int, int]]]
        """
        adj_list = {i: [] for i in range(len(self.vertices))}

        for edge in self.edges:
            v1_idx = self.vertices.index(edge.v1)
            v2_idx = self.vertices.index(edge.v2)
            weight = edge.weight

            adj_list[v1_idx].append((v2_idx, weight))
            if not self.directed:
                adj_list[v2_idx].append((v1_idx, weight))

        return adj_list

    def get_adjacency_matrix(self) -> List[List[int]]:
        """
        Получает граф в виде матрицы смежности

        :return: Матрица смежности размером n×n, где n - количество вершин
        :rtype: List[List[int]]
        """
        n = len(self.vertices)
        matrix = [[0] * n for _ in range(n)]

        for edge in self.edges:
            v1_idx = self.vertices.index(edge.v1)
            v2_idx = self.vertices.index(edge.v2)
            weight = edge.weight

            matrix[v1_idx][v2_idx] = weight
            if not self.directed:
                matrix[v2_idx][v1_idx] = weight

        return matrix
