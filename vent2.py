import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import itertools
from enum import Enum
import json
import os
from datetime import datetime
from collections import deque

class GateType(Enum):
    # типы логических вентилей
    AND = "AND"
    OR = "OR"
    NOT = "NOT"
    NAND = "NAND"
    NOR = "NOR"
    XOR = "XOR"
    XNOR = "XNOR"
    INPUT = "INPUT"
    OUTPUT = "OUTPUT"

class LogicGate:
    # класс для логических вентилей
    @staticmethod
    def evaluate(gate_type, inputs):
        # вычисление выхода вентиля
        if gate_type == GateType.AND:
            return all(inputs)
        elif gate_type == GateType.OR:
            return any(inputs)
        elif gate_type == GateType.NOT:
            return not inputs[0] if inputs else False
        elif gate_type == GateType.NAND:
            return not all(inputs)
        elif gate_type == GateType.NOR:
            return not any(inputs)
        elif gate_type == GateType.XOR:
            if len(inputs) < 2:
                return False
            return inputs[0] != inputs[1]
        elif gate_type == GateType.XNOR:
            if len(inputs) < 2:
                return False
            return inputs[0] == inputs[1]
        elif gate_type == GateType.OUTPUT:
            return inputs[0] if inputs else False
        return False
    
    @staticmethod
    def get_input_count(gate_type):
        # количество входов для вентиля
        if gate_type == GateType.NOT:
            return 1
        elif gate_type == GateType.INPUT:
            return 0
        elif gate_type == GateType.OUTPUT:
            return 1
        return 2

    @staticmethod
    def get_gate_symbol(gate_type):
        # символьное обозначение вентиля
        symbols = {
            GateType.AND: "∧",
            GateType.OR: "∨",
            GateType.NOT: "¬",
            GateType.NAND: "⊼",
            GateType.NOR: "⊽",
            GateType.XOR: "⊕",
            GateType.XNOR: "⊙",
            GateType.INPUT: "IN",
            GateType.OUTPUT: "OUT"
        }
        return symbols.get(gate_type, str(gate_type.value))

class GateWidget:
    # графическое представление вентиля
    def __init__(self, canvas, gate_type, x, y, gate_id, label="", value=False):
        self.canvas = canvas
        self.gate_type = gate_type
        self.x = x
        self.y = y
        self.id = gate_id
        self.label = label if label else str(gate_id)
        self.width = 80
        self.height = 60
        self.input_points = []
        self.output_points = []
        self.selected = False
        self.value = value
        self.connections = []
        self.input_connectors = []
        self.output_connector = None
        self.input_values = {}  
        self.output_value = False
        self.colors = {
            GateType.INPUT: "#90EE90",  # светло-зеленый
            GateType.OUTPUT: "#ADD8E6",  # светло-голубой
            GateType.NOT: "#FFB6C1",     # светло-розовый
        }
        self.default_color = "#E6E6FA"  # лавандовый
        self.draw()
        self.update_connection_points()
        # устанавливаем выходное значение равным значению вентиля
        self.output_value = self.value

    def draw(self):
        # отрисовка вентиля на холсте
        color = self.colors.get(self.gate_type, self.default_color)
        outline_color = "red" if self.selected else "black"
        outline_width = 3 if self.selected else 1
        # для входных вентилей меняем цвет если значение = True
        if self.gate_type == GateType.INPUT and self.value:
            color = "#32CD32"  # ярко-зеленый
        elif self.gate_type == GateType.OUTPUT and self.output_value:
            color = "#87CEEB"  # более яркий голубой при значении 1
        self.rect = self.canvas.create_rectangle(
            self.x - self.width//2, self.y - self.height//2,
            self.x + self.width//2, self.y + self.height//2,
            fill=color, outline=outline_color, width=outline_width,
            tags=("gate", f"gate_{self.id}")
        )
        # текст (название вентиля)
        text = self.label
        if self.gate_type != GateType.INPUT and self.gate_type != GateType.OUTPUT:
            symbol = LogicGate.get_gate_symbol(self.gate_type)
            text = f"{symbol}\n{self.label}"
        # добавляем значение для входных вентилей
        if self.gate_type == GateType.INPUT:
            text = f"{text}\n{'1' if self.value else '0'}"
        elif self.gate_type == GateType.OUTPUT:
            text = f"{text}\n{'1' if self.output_value else '0'}"
        self.text = self.canvas.create_text(
            self.x, self.y,
            text=text,
            font=("Arial", 10, "bold"),
            tags=("gate", f"gate_{self.id}")
        )
        # создаем точки для подключения
        self.create_connection_points()

    def create_connection_points(self):
        # создание точек для соединений
        # точки для входа (слева)
        if self.gate_type != GateType.INPUT:
            count = LogicGate.get_input_count(self.gate_type)
            for i in range(count):
                y_offset = -self.height//4 + i * (self.height//2) + 5
                x_pos = self.x - self.width//2
                y_pos = self.y + y_offset
                connector = self.canvas.create_oval(
                    x_pos - 5, y_pos - 5,
                    x_pos + 5, y_pos + 5,
                    fill="blue", outline="black", width=1,
                    tags=("input_point", f"gate_{self.id}", f"input_{i}")
                )
                self.input_connectors.append(connector)
                self.input_values[i] = False  # инициализируем значения входов  
        # точка для выхода (справа)
        if self.gate_type != GateType.OUTPUT:
            x_pos = self.x + self.width//2
            y_pos = self.y      
            self.output_connector = self.canvas.create_oval(
                x_pos - 5, y_pos - 5,
                x_pos + 5, y_pos + 5,
                fill="green", outline="black", width=1,
                tags=("output_point", f"gate_{self.id}")
            )

    def update_connection_points(self):
        # обновление координат точек подключения
        self.input_points = []
        self.output_points = []
        
        if self.gate_type != GateType.INPUT:
            count = LogicGate.get_input_count(self.gate_type)
            for i in range(count):
                y_offset = -self.height//4 + i * (self.height//2) + 5
                self.input_points.append((self.x - self.width//2, self.y + y_offset))
        
        if self.gate_type != GateType.OUTPUT:
            self.output_points.append((self.x + self.width//2, self.y))

    def move(self, dx, dy):
        # перемещение вентиля
        self.x += dx
        self.y += dy
        # перемещаем все графические элементы вентиля
        items = self.canvas.find_withtag(f"gate_{self.id}")
        for item in items:
            self.canvas.move(item, dx, dy)
        self.update_connection_points()    
        # обновляем соединения
        for connection in self.connections:
            if connection.from_gate == self or connection.to_gate == self:
                connection.update_position()

    def set_selected(self, selected):
        # установка состояния выделения
        self.selected = selected
        outline_color = "red" if selected else "black"
        outline_width = 3 if selected else 1
        self.canvas.itemconfig(self.rect, outline=outline_color, width=outline_width)

    def get_input_point(self, index=0):
        # получение координат точки входа
        if index < len(self.input_points):
            return self.input_points[index]
        return None

    def get_output_point(self):
        # получение координат точки выхода
        if self.output_points:
            return self.output_points[0]
        return None

    def is_point_inside(self, x, y):
        # проверка, находится ли точка внутри вентиля
        return (self.x - self.width//2 <= x <= self.x + self.width//2 and
                self.y - self.height//2 <= y <= self.y + self.height//2)

    def find_connector_at(self, x, y):
        # поиск коннектора в заданных координатах
        # проверяем выходной коннектор
        if self.output_connector:
            coords = self.canvas.coords(self.output_connector)
            if (coords[0] <= x <= coords[2] and coords[1] <= y <= coords[3]):
                return "output", 0
        # проверяем входные коннекторы
        for i, connector in enumerate(self.input_connectors):
            coords = self.canvas.coords(connector)
            if (coords[0] <= x <= coords[2] and coords[1] <= y <= coords[3]):
                return "input", i
        return None, -1

    def set_input_value(self, index, value):
        # установка значения на входе
        if index in self.input_values:
            self.input_values[index] = value

    def get_input_values(self):
        # получение значений всех входов
        return [self.input_values.get(i, False) for i in range(len(self.input_connectors))]

    def evaluate(self):
        # вычисление выхода вентиля
        if self.gate_type == GateType.INPUT:
            self.output_value = self.value
        elif self.gate_type == GateType.OUTPUT:
            # выходной вентиль просто передает значение с входа
            input_vals = self.get_input_values()
            self.output_value = input_vals[0] if input_vals else False
        else:
            input_vals = self.get_input_values()
            self.output_value = LogicGate.evaluate(self.gate_type, input_vals)
        return self.output_value

    def set_value(self, value):
        # установка значения (для input вентилей)
        self.value = value
        self.output_value = value  # обновляем выходное значение
        # перерисовываем вентиль с новым значением
        items = self.canvas.find_withtag(f"gate_{self.id}")
        for item in items:
            self.canvas.delete(item)
        self.draw()

    def update_display(self):
        # обновление отображения вентиля
        # обновляем цвет прямоугольника
        color = self.colors.get(self.gate_type, self.default_color)
        if self.gate_type == GateType.INPUT and self.value:
            color = "#32CD32"  # ярко-зеленый
        elif self.gate_type == GateType.OUTPUT and self.output_value:
            color = "#87CEEB"  # более яркий голубой при значении 1
        self.canvas.itemconfig(self.rect, fill=color)
        # обновляем текст
        text = self.label
        if self.gate_type != GateType.INPUT and self.gate_type != GateType.OUTPUT:
            symbol = LogicGate.get_gate_symbol(self.gate_type)
            text = f"{symbol}\n{self.label}"
        if self.gate_type == GateType.INPUT:
            text = f"{text}\n{'1' if self.value else '0'}"
        elif self.gate_type == GateType.OUTPUT:
            text = f"{text}\n{'1' if self.output_value else '0'}"
        self.canvas.itemconfig(self.text, text=text)

    def to_dict(self):
        # преобразование вентиля в словарь для сохранения
        return {
            'type': self.gate_type.value,
            'x': self.x,
            'y': self.y,
            'id': self.id,
            'label': self.label,
            'value': self.value if self.gate_type == GateType.INPUT else False
        }

    @staticmethod
    def from_dict(canvas, data):
        # создание вентиля из словаря
        gate_type = GateType(data['type'])
        gate = GateWidget(
            canvas, gate_type, 
            data['x'], data['y'], 
            data['id'], data['label'],
            data.get('value', False)
        )
        return gate

class Connection:
    # соединение между вентилями
    def __init__(self, canvas, from_gate, to_gate, from_point, to_point, to_input_index):
        self.canvas = canvas
        self.from_gate = from_gate
        self.to_gate = to_gate
        self.from_point = from_point
        self.to_point = to_point
        self.to_input_index = to_input_index
        self.line = None
        self.value = False
        self.draw()

    def draw(self):
        # отрисовка соединения
        x1, y1 = self.from_point
        x2, y2 = self.to_point
        # цвет в зависимости от значения
        color = "red" if self.value else "black"
        self.line = self.canvas.create_line(
            x1, y1, x2, y2,
            fill=color, width=2, arrow=tk.LAST,
            tags=("connection", f"conn_{id(self)}")
        )

    def update_position(self):
        # обновление позиции соединения
        if self.line:
            self.canvas.delete(self.line)
            self.from_point = self.from_gate.get_output_point()
        self.to_point = self.to_gate.get_input_point(self.to_input_index)
        
        if self.from_point and self.to_point:
            self.draw()

    def set_value(self, value):
        # установка значения и обновление цвета
        self.value = value
        color = "red" if value else "black"
        if self.line:
            self.canvas.itemconfig(self.line, fill=color)

    def to_dict(self):
        # преобразование соединения в словарь для сохранения
        return {
            'from_gate_id': self.from_gate.id,
            'to_gate_id': self.to_gate.id,
            'to_input_index': self.to_input_index
        }

    @staticmethod
    def from_dict(canvas, data, gates_dict):
        # создание соединения из словаря
        from_gate = gates_dict.get(data['from_gate_id'])
        to_gate = gates_dict.get(data['to_gate_id'])
        if from_gate and to_gate:
            from_point = from_gate.get_output_point()
            to_point = to_gate.get_input_point(data['to_input_index'])
            
            if from_point and to_point:
                return Connection(
                    canvas, from_gate, to_gate,
                    from_point, to_point, data['to_input_index']
                )
        return None

class CircuitSimulatorGUI:
    # графический интерфейс симулятора схем
    def __init__(self, root):
        self.root = root
        self.root.title("графический симулятор логических вентилей")
        self.root.geometry("1400x800")
        # текущий файл схемы
        self.current_file = None
        # состояние приложения
        self.gates = {}
        self.connections = []
        self.selected_gate = None
        self.dragging = False
        self.drag_start = (0, 0)
        self.connection_mode = False
        self.connection_start = None
        self.connection_start_gate = None
        self.connection_start_type = None
        self.connection_start_index = -1
        self.next_gate_id = 1
        self.input_gates = {}
        self.output_gates = {}
        # создаем меню
        self.create_menu()
        # создаем интерфейс
        self.setup_ui()
        # привязываем события
        self.bind_events()
        # флаг видимости таблицы истинности
        self.table_visible = True

    def create_menu(self):
        # создание меню программы
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        # меню "файл"
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="файл", menu=file_menu)
        file_menu.add_command(label="новая схема", command=self.new_circuit, accelerator="ctrl+n")
        file_menu.add_command(label="открыть...", command=self.open_circuit, accelerator="ctrl+o")
        file_menu.add_command(label="сохранить", command=self.save_circuit, accelerator="ctrl+s")
        file_menu.add_command(label="сохранить как...", command=self.save_circuit_as, accelerator="ctrl+shift+s")
        file_menu.add_separator()
        file_menu.add_command(label="экспорт таблицы...", command=self.export_truth_table)
        file_menu.add_separator()
        file_menu.add_command(label="выход", command=self.root.quit)
        # меню "правка"
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="правка", menu=edit_menu)
        edit_menu.add_command(label="удалить выделенное", command=self.delete_selected, accelerator="del")
        edit_menu.add_separator()
        edit_menu.add_command(label="выделить всё", command=self.select_all, accelerator="ctrl+a")
        edit_menu.add_command(label="снять выделение", command=self.deselect_all)
        # меню "инструменты"
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="инструменты", menu=tools_menu)
        tools_menu.add_command(label="установить значения входов", command=self.set_input_values)
        tools_menu.add_command(label="показать значения", command=self.show_values)
        tools_menu.add_command(label="тестировать схему", command=self.test_circuit)
        tools_menu.add_separator()
        tools_menu.add_command(label="таблица истинности", command=self.generate_and_show_truth_table)
        # меню "справка"
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="справка", menu=help_menu)
        help_menu.add_command(label="о программе", command=self.about)
        help_menu.add_command(label="справка", command=self.show_help)
        # привязываем горячие клавиши
        self.root.bind("<Control-n>", lambda e: self.new_circuit())
        self.root.bind("<Control-o>", lambda e: self.open_circuit())
        self.root.bind("<Control-s>", lambda e: self.save_circuit())
        self.root.bind("<Control-S>", lambda e: self.save_circuit_as())
        self.root.bind("<Delete>", lambda e: self.delete_selected())
        self.root.bind("<Control-a>", lambda e: self.select_all())

    def setup_ui(self):
        # создание пользовательского интерфейса
        # основные фреймы
        main_frame = ttk.Frame(self.root, padding="5")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        # настройка весов
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        # панель инструментов слева
        toolbar = ttk.LabelFrame(main_frame, text="инструменты", padding="10")
        toolbar.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        # кнопки для добавления вентилей
        ttk.Label(toolbar, text="добавить вентиль:").grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky=tk.W)
        gate_buttons = [
            ("вход (IN)", GateType.INPUT),
            ("выход (OUT)", GateType.OUTPUT),
            ("и (AND)", GateType.AND),
            ("или (OR)", GateType.OR),
            ("не (NOT)", GateType.NOT),
            ("и-не (NAND)", GateType.NAND),
            ("или-не (NOR)", GateType.NOR),
            ("XOR", GateType.XOR),
            ("XNOR", GateType.XNOR)
        ]
        for i, (text, gate_type) in enumerate(gate_buttons):
            btn = ttk.Button(toolbar, text=text, 
                            command=lambda gt=gate_type: self.add_gate_to_canvas(gt))
            btn.grid(row=i+1, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        # кнопки управления
        ttk.Separator(toolbar, orient='horizontal').grid(row=10, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))
        self.conn_btn = ttk.Button(toolbar, text="режим соединений", 
                                  command=self.toggle_connection_mode)
        self.conn_btn.grid(row=11, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(toolbar, text="установить значения", 
                  command=self.set_input_values).grid(row=12, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(toolbar, text="очистить всё", 
                  command=self.clear_all).grid(row=13, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        ttk.Separator(toolbar, orient='horizontal').grid(row=14, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))
        # генерация таблицы истинности и тестирование
        ttk.Button(toolbar, text="таблица истинности", 
                  command=self.generate_and_show_truth_table).grid(row=15, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(toolbar, text="тестировать схему", 
                  command=self.test_circuit).grid(row=16, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        # кнопка "показать значения"
        ttk.Button(toolbar, text="показать значения", 
                  command=self.show_values).grid(row=17, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        # информационная панель
        info_frame = ttk.LabelFrame(toolbar, text="информация", padding="5")
        info_frame.grid(row=18, column=0, columnspan=2, pady=(20, 0), sticky=(tk.W, tk.E))
        self.info_label = ttk.Label(info_frame, text="выберите элемент или\nдобавьте новый вентиль")
        self.info_label.pack()
        # холст для рисования схемы
        self.canvas_frame = ttk.LabelFrame(main_frame, text="схема", padding="5")
        self.canvas_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        # холст с прокруткой
        self.canvas = tk.Canvas(self.canvas_frame, bg="white", width=900, height=650)
        self.canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        # полосы прокрутки
        v_scrollbar = ttk.Scrollbar(self.canvas_frame, orient="vertical", command=self.canvas.yview)
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar = ttk.Scrollbar(self.canvas_frame, orient="horizontal", command=self.canvas.xview)
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        self.canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        self.canvas.configure(scrollregion=(-100, -100, 1000, 800))
        self.canvas_frame.columnconfigure(0, weight=1)
        self.canvas_frame.rowconfigure(0, weight=1)
        # панель таблицы истинности справа
        self.table_frame = ttk.LabelFrame(main_frame, text="таблица истинности", padding="5", width=300)
        self.table_frame.grid(row=0, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        self.table_frame.grid_propagate(False)
        # таблица
        self.tree = ttk.Treeview(self.table_frame, height=25)
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        # скроллбар для таблицы
        table_scrollbar = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        table_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=table_scrollbar.set)
        # горизонтальная прокрутка для таблицы
        h_table_scrollbar = ttk.Scrollbar(self.table_frame, orient="horizontal", command=self.tree.xview)
        h_table_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        self.tree.configure(xscrollcommand=h_table_scrollbar.set)
        self.table_frame.columnconfigure(0, weight=1)
        self.table_frame.rowconfigure(0, weight=1)
        # кнопка "скрыть/показать таблицу"
        self.toggle_frame = ttk.Frame(main_frame)
        self.toggle_frame.grid(row=1, column=2, sticky=(tk.W, tk.E), pady=(5, 0))
        self.toggle_table_btn = ttk.Button(self.toggle_frame, text="скрыть таблицу", 
                                          command=self.toggle_truth_table)
        self.toggle_table_btn.pack(fill=tk.X)
        # статус бар
        self.status_bar = ttk.Label(main_frame, text="готово", relief=tk.SUNKEN)
        self.status_bar.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(5, 0))
        self.update_status("добавьте вентили из панели слева, затем включите режим соединений")

    def toggle_truth_table(self):
        # переключение видимости таблицы истинности
        if self.table_visible:
            # скрыть таблицу
            self.table_frame.grid_remove()
            self.toggle_frame.grid_remove()
            self.table_visible = False
            # расширить холст
            self.canvas_frame.grid(column=1, columnspan=2)
        else:
            # показать таблицу
            self.table_frame.grid()
            self.toggle_frame.grid()
            self.table_visible = True
            # уменьшить холст
            self.canvas_frame.grid(column=1, columnspan=1)
        # обновить текст кнопки
        self.update_toggle_button_text()

    def update_toggle_button_text(self):
        # обновление текста кнопки переключения таблицы
        if self.table_visible:
            self.toggle_table_btn.config(text="скрыть таблицу")
        else:
            self.toggle_table_btn.config(text="показать таблицу")

    def show_truth_table(self):
        # показать таблицу истинности
        if not self.table_visible:
            self.toggle_truth_table()

    def generate_and_show_truth_table(self):
        # сгенерировать и показать таблицу истинности
        self.generate_truth_table()
        self.show_truth_table()

    def bind_events(self):
        # привязка событий к холсту
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        self.canvas.bind("<Double-Button-1>", self.on_canvas_double_click)
        # для прокрутки
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.canvas.bind("<Button-4>", self.on_mousewheel)
        self.canvas.bind("<Button-5>", self.on_mousewheel)

    def on_mousewheel(self, event):
        # обработка прокрутки колесика мыши
        if event.num == 5 or event.delta < 0:
            self.canvas.yview_scroll(1, "units")
        elif event.num == 4 or event.delta > 0:
            self.canvas.yview_scroll(-1, "units")

    def add_gate_to_canvas(self, gate_type):
        # добавление вентиля на холст
        # центр видимой области холста
        x = 400
        y = 300
        gate_id = f"G{self.next_gate_id}"
        self.next_gate_id += 1
        # для входов и выходов создаем специальные имена
        label = gate_id
        if gate_type == GateType.INPUT:
            input_name = f"IN{len(self.input_gates) + 1}"
            label = input_name
            self.input_gates[gate_id] = input_name
            initial_value = False
        elif gate_type == GateType.OUTPUT:
            output_name = f"OUT{len(self.output_gates) + 1}"
            label = output_name
            self.output_gates[gate_id] = output_name
            initial_value = False
        else:
            initial_value = False
        # создаем вентиль с начальным значением
        gate = GateWidget(self.canvas, gate_type, x, y, gate_id, label, initial_value)
        self.gates[gate_id] = gate
        # обновляем область прокрутки
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.update_status(f"добавлен вентиль: {label}")

    def on_canvas_click(self, event):
        # обработка клика на холсте
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        # снимаем выделение со всех вентилей
        for gate in self.gates.values():
            gate.set_selected(False)
        self.selected_gate = None
        if self.connection_mode:
            self.handle_connection_click(x, y)
        else:
            # ищем вентиль, на который кликнули
            clicked_gate = None
            for gate in self.gates.values():
                if gate.is_point_inside(x, y):
                    clicked_gate = gate
                    break
            if clicked_gate:
                # выделяем вентиль
                clicked_gate.set_selected(True)
                self.selected_gate = clicked_gate
                self.dragging = True
                self.drag_start = (x, y)
                # обновляем информацию
                gate_info = f"{clicked_gate.label} ({clicked_gate.gate_type.value})"
                gate_value = clicked_gate.output_value if clicked_gate.gate_type != GateType.INPUT else clicked_gate.value
                gate_info += f"\nзначение: {'1' if gate_value else '0'}"
                self.info_label.config(text=gate_info)
                self.update_status(f"выбран вентиль: {clicked_gate.label}")
            else:
                self.info_label.config(text="клик на пустой области")
                self.update_status("готово")

    def on_canvas_double_click(self, event):
        # обработка двойного клика на холсте
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        # ищем вентиль, на который кликнули
        clicked_gate = None
        for gate in self.gates.values():
            if gate.is_point_inside(x, y):
                clicked_gate = gate
                break
        if clicked_gate and clicked_gate.gate_type == GateType.INPUT:
            # переключаем значение входного вентиля
            new_value = not clicked_gate.value
            clicked_gate.set_value(new_value)
            self.update_status(f"значение {clicked_gate.label} изменено на {'1' if new_value else '0'}")
            # обновляем информацию о вентиле
            gate_info = f"{clicked_gate.label} ({clicked_gate.gate_type.value})"
            gate_info += f"\nзначение: {'1' if new_value else '0'}"
            self.info_label.config(text=gate_info)
            # пересчитываем схему и обновляем отображение
            self.evaluate_circuit()

    def handle_connection_click(self, x, y):
        # обработка клика в режиме соединений
        # проверяем, кликнули ли на коннектор какого-либо вентиля
        clicked_gate = None
        connector_type = None
        connector_index = -1
        for gate in self.gates.values():
            c_type, c_index = gate.find_connector_at(x, y)
            if c_type:
                clicked_gate = gate
                connector_type = c_type
                connector_index = c_index
                break
        # если клик не на коннекторе
        if clicked_gate is None:
            self.cancel_connection()
            return
        # если начало соединения еще не установлено
        if self.connection_start is None:
            # соединение должно начинаться с выхода
            if connector_type == "output":
                self.connection_start = clicked_gate.get_output_point()
                self.connection_start_gate = clicked_gate
                self.connection_start_type = "output"
                self.connection_start_index = connector_index
                # создаем временную линию
                self.temp_line = self.canvas.create_line(
                    self.connection_start[0], self.connection_start[1],
                    x, y,
                    fill="blue", width=2, dash=(4, 2),
                    tags=("temp_line")
                )
                self.update_status(f"начало соединения от {clicked_gate.label}")
            else:
                self.update_status("соединение должно начинаться от выхода вентиля")
        else:
            # завершение соединения
            # проверяем, что начало соединения установлено
            if self.connection_start_gate is None:
                self.cancel_connection()
                self.update_status("ошибка: начало соединения потеряно")
                return
            # соединение должно заканчиваться на входе другого вентиля
            if connector_type == "input" and clicked_gate != self.connection_start_gate:
                to_point = clicked_gate.get_input_point(connector_index)
                if to_point:
                    self.create_connection(
                        self.connection_start_gate,
                        clicked_gate,
                        self.connection_start,
                        to_point,
                        connector_index
                    )
                    self.cancel_connection()
                    self.update_status(f"соединение создано: {self.connection_start_gate.label} -> {clicked_gate.label}")
                    # после создания соединения обновляем значения в схеме
                    self.evaluate_circuit()
                else:
                    self.update_status("ошибка: не найдена точка входа")
                    self.cancel_connection()
            else:
                self.update_status("соединение должно заканчиваться на входе другого вентиля")
                self.cancel_connection()

    def cancel_connection(self):
        # отмена текущего соединения
        self.connection_start = None
        self.connection_start_gate = None
        self.connection_start_type = None
        self.connection_start_index = -1
        # удаляем временную линию
        if hasattr(self, 'temp_line'):
            self.canvas.delete(self.temp_line)

    def create_connection(self, from_gate, to_gate, from_point, to_point, to_input_index):
        # создание соединения между вентилями
        # проверяем, не существует ли уже такое соединение
        for conn in self.connections:
            if (conn.to_gate == to_gate and 
                conn.to_input_index == to_input_index):
                # удаляем старое соединение
                self.canvas.delete(conn.line)
                self.connections.remove(conn)
                break
        # создаем новое соединение
        connection = Connection(
            self.canvas, from_gate, to_gate,
            from_point, to_point, to_input_index
        )
        # добавляем в списки
        self.connections.append(connection)
        from_gate.connections.append(connection)
        to_gate.connections.append(connection)
        # обновляем значения соединений
        connection.set_value(from_gate.output_value)

    def on_canvas_drag(self, event):
        # обработка перетаскивания на холсте
        if self.connection_mode and hasattr(self, 'temp_line'):
            # обновляем временную линию в режиме соединений
            x = self.canvas.canvasx(event.x)
            y = self.canvas.canvasy(event.y)
            start_x, start_y = self.connection_start
            self.canvas.coords(self.temp_line, start_x, start_y, x, y)
        elif self.dragging and self.selected_gate:
            # перетаскиваем вентиль
            x = self.canvas.canvasx(event.x)
            y = self.canvas.canvasy(event.y)
            dx = x - self.drag_start[0]
            dy = y - self.drag_start[1]
            if abs(dx) > 1 or abs(dy) > 1:  # минимальное перемещение
                self.selected_gate.move(dx, dy)
                self.drag_start = (x, y)
                # обновляем область прокрутки
                self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def on_canvas_release(self, event):
        # обработка отпускания кнопки мыши
        self.dragging = False

    def toggle_connection_mode(self):
        # переключение режима соединений
        self.connection_mode = not self.connection_mode
        if self.connection_mode:
            self.conn_btn.config(text="обычный режим")
            self.update_status("режим соединений: кликните на выход вентиля, затем на вход другого вентиля")
        else:
            self.conn_btn.config(text="режим соединений")
            self.update_status("обычный режим")
            self.cancel_connection()

    # файловые операции
    def new_circuit(self):
        # создание новой схемы
        if self.current_file or len(self.gates) > 0:
            if not messagebox.askyesno("новая схема", 
                                      "создать новую схему? все несохраненные изменения будут потеряны."):
                return
        self.clear_all()
        self.current_file = None
        self.root.title("графический симулятор логических вентилей - новая схема")
        self.update_status("создана новая схема")

    def open_circuit(self):
        # открытие схемы из файла
        if self.current_file or len(self.gates) > 0:
            if not messagebox.askyesno("открыть схему", 
                                      "открыть другую схему? все несохраненные изменения будут потеряны."):
                return
        file_path = filedialog.askopenfilename(
            title="открыть схему",
            filetypes=[
                ("схемы логических вентилей", "*.lgc"),
                ("json файлы", "*.json"),
                ("все файлы", "*.*")
            ]
        )
        if file_path:
            self.load_circuit_from_file(file_path)

    def save_circuit(self):
        # сохранение схемы
        if self.current_file:
            self.save_circuit_to_file(self.current_file)
        else:
            self.save_circuit_as()

    def save_circuit_as(self):
        # сохранение схемы под новым именем
        file_path = filedialog.asksaveasfilename(
            title="сохранить схему как",
            defaultextension=".lgc",
            filetypes=[
                ("схемы логических вентилей", "*.lgc"),
                ("json файлы", "*.json"),
                ("все файлы", "*.*")
            ]
        )
        if file_path:
            self.save_circuit_to_file(file_path)

    def save_circuit_to_file(self, file_path):
        # сохранение схемы в файл
        try:
            # подготавливаем данные для сохранения
            circuit_data = {
                'metadata': {
                    'version': '1.0',
                    'created': datetime.now().isoformat(),
                    'description': 'схема логических вентилей'
                },
                'gates': [],
                'connections': [],
                'next_gate_id': self.next_gate_id,
                'input_gates': self.input_gates,
                'output_gates': self.output_gates
            }
            # сохраняем вентили
            for gate in self.gates.values():
                circuit_data['gates'].append(gate.to_dict())
            # сохраняем соединения
            for conn in self.connections:
                circuit_data['connections'].append(conn.to_dict())
            # записываем в файл
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(circuit_data, f, indent=2, ensure_ascii=False)
            self.current_file = file_path
            self.root.title(f"графический симулятор логических вентилей - {os.path.basename(file_path)}")
            self.update_status(f"схема сохранена: {file_path}")
        except Exception as e:
            messagebox.showerror("ошибка сохранения", f"не удалось сохранить схему: {str(e)}")

    def load_circuit_from_file(self, file_path):
        # загрузка схемы из файла
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                circuit_data = json.load(f)
            # очищаем текущую схему
            self.clear_all()
            # загружаем вентили
            for gate_data in circuit_data['gates']:
                gate = GateWidget.from_dict(self.canvas, gate_data)
                self.gates[gate.id] = gate
            # восстанавливаем входные и выходные вентили
            if 'input_gates' in circuit_data:
                self.input_gates = circuit_data['input_gates']
            if 'output_gates' in circuit_data:
                self.output_gates = circuit_data['output_gates']
            # загружаем соединения
            if 'connections' in circuit_data:
                for conn_data in circuit_data['connections']:
                    conn = Connection.from_dict(self.canvas, conn_data, self.gates)
                    if conn:
                        self.connections.append(conn)
                        conn.from_gate.connections.append(conn)
                        conn.to_gate.connections.append(conn)
            # восстанавливаем счетчик id
            if 'next_gate_id' in circuit_data:
                self.next_gate_id = circuit_data['next_gate_id']
            self.current_file = file_path
            self.root.title(f"графический симулятор логических вентилей - {os.path.basename(file_path)}")
            # обновляем область прокрутки
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
            self.update_status(f"схема загружена: {file_path}")
            # вычисляем схему
            self.evaluate_circuit()
        except Exception as e:
            messagebox.showerror("ошибка загрузки", f"не удалось загрузить схему: {str(e)}")

    def export_truth_table(self):
        # экспорт таблицы истинности в файл
        if not self.input_gates or not self.output_gates:
            messagebox.showwarning("предупреждение", "нет данных для экспорта")
            return
        file_path = filedialog.asksaveasfilename(
            title="экспорт таблицы истинности",
            defaultextension=".txt",
            filetypes=[
                ("текстовые файлы", "*.txt"),
                ("csv файлы", "*.csv"),
                ("все файлы", "*.*")
            ]
        )
        if file_path:
            try:
                # получаем данные из таблицы
                columns = self.tree['columns']
                if not columns:
                    messagebox.showwarning("предупреждение", "таблица истинности пуста")
                    return
                with open(file_path, 'w', encoding='utf-8') as f:
                    # записываем заголовки
                    f.write("\t".join(columns) + "\n")
                    # записываем данные
                    for item in self.tree.get_children():
                        values = self.tree.item(item)['values']
                        f.write("\t".join(map(str, values)) + "\n")
                self.update_status(f"таблица истинности экспортирована: {file_path}")
                messagebox.showinfo("успех", "таблица истинности успешно экспортирована")
            except Exception as e:
                messagebox.showerror("ошибка экспорта", f"не удалось экспортировать таблицу: {str(e)}")

    # операции с элементами схемы
    def delete_selected(self, event=None):
        # удаление выделенного элемента
        if self.selected_gate:
            # удаляем все соединения, связанные с этим вентилем
            connections_to_remove = []
            for conn in self.connections:
                if conn.from_gate == self.selected_gate or conn.to_gate == self.selected_gate:
                    connections_to_remove.append(conn)
            for conn in connections_to_remove:
                self.canvas.delete(conn.line)
                self.connections.remove(conn)
            # удаляем вентиль с холста
            items = self.canvas.find_withtag(f"gate_{self.selected_gate.id}")
            for item in items:
                self.canvas.delete(item)
            # удаляем из словарей
            gate_id = self.selected_gate.id
            if gate_id in self.input_gates:
                del self.input_gates[gate_id]
            if gate_id in self.output_gates:
                del self.output_gates[gate_id]
            del self.gates[gate_id]
            self.selected_gate = None
            self.update_status("вентиль удален")
            self.evaluate_circuit()

    def select_all(self):
        # выделение всех вентилей
        for gate in self.gates.values():
            gate.set_selected(True)
        self.update_status(f"выделено {len(self.gates)} вентилей")

    def deselect_all(self):
        # снятие выделения со всех вентилей
        for gate in self.gates.values():
            gate.set_selected(False)
        self.selected_gate = None
        self.update_status("снято выделение")

    # управление значениями входов
    def set_input_values(self):
        # установка значений входных вентилей
        if not self.input_gates:
            messagebox.showwarning("предупреждение", "нет входных вентилей")
            return
        # создаем окно для установки значений
        input_window = tk.Toplevel(self.root)
        input_window.title("установка значений входов")
        input_window.geometry("400x300")
        input_window.transient(self.root)
        input_window.grab_set()
        # фрейм для содержимого
        content_frame = ttk.Frame(input_window, padding="20")
        content_frame.pack(fill=tk.BOTH, expand=True)
        ttk.Label(content_frame, text="установите значения входных сигналов:", 
                 font=("Arial", 12, "bold")).pack(pady=(0, 20))
        # словарь для хранения переменных и их виджетов
        self.input_vars = {}
        # создаем поля для каждого входного вентиля
        for gate_id, input_name in sorted(self.input_gates.items()):
            if gate_id in self.gates:
                gate = self.gates[gate_id]
                frame = ttk.Frame(content_frame)
                frame.pack(fill=tk.X, pady=5)
                ttk.Label(frame, text=f"{input_name}:", width=10).pack(side=tk.LEFT)
                var = tk.IntVar(value=1 if gate.value else 0)
                self.input_vars[gate_id] = (var, gate)
                # радиокнопки для выбора 0 или 1
                ttk.Radiobutton(frame, text="0", variable=var, value=0).pack(side=tk.LEFT, padx=5)
                ttk.Radiobutton(frame, text="1", variable=var, value=1).pack(side=tk.LEFT, padx=5)
                # кнопка для переключения значения
                ttk.Button(frame, text="переключить", 
                          command=lambda g=gate, v=var: self.toggle_gate_value_in_dialog(g, v)).pack(side=tk.LEFT, padx=10)
        # кнопки управления
        button_frame = ttk.Frame(content_frame)
        button_frame.pack(pady=20)
        ttk.Button(button_frame, text="применить", 
                  command=lambda: self.apply_input_values(input_window)).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="случайные", 
                  command=self.set_random_values).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="отмена", 
                  command=input_window.destroy).pack(side=tk.LEFT, padx=5)

    def toggle_gate_value_in_dialog(self, gate, var):
        # переключение значения вентиля в диалоговом окне
        if gate.gate_type == GateType.INPUT:
            new_value = not gate.value
            gate.set_value(new_value)
            var.set(1 if new_value else 0)
            # обновляем схему
            self.evaluate_circuit()

    def apply_input_values(self, window):
        # применение выбранных значений
        for gate_id, (var, gate) in self.input_vars.items():
            if gate.gate_type == GateType.INPUT:
                new_value = var.get() == 1
                gate.set_value(new_value)
        window.destroy()
        self.input_vars.clear()
        # обновляем схему
        self.evaluate_circuit()
        self.update_status("значения входов установлены")

    def set_random_values(self):
        # установка случайных значений
        import random
        for var, gate in self.input_vars.values():
            new_value = random.randint(0, 1)
            var.set(new_value)
            gate.set_value(new_value == 1)
        self.evaluate_circuit()

    # ключевой исправленный метод вычисления схемы
    def evaluate_circuit(self):
        # вычисление текущей схемы
        if not self.input_gates:
            return {}
        # сбрасываем все значения
        for gate in self.gates.values():
            if gate.gate_type != GateType.INPUT:
                for i in gate.input_values:
                    gate.input_values[i] = False
                gate.output_value = False
        for conn in self.connections:
            conn.value = False
            conn.set_value(False)
        # строим граф зависимостей
        graph = {gate: [] for gate in self.gates.values()}
        in_degree = {gate: 0 for gate in self.gates.values()}
        # заполняем граф на основе соединений
        for conn in self.connections:
            if conn.from_gate in self.gates.values() and conn.to_gate in self.gates.values():
                graph[conn.from_gate].append(conn.to_gate)
                in_degree[conn.to_gate] += 1
        # очередь для вентилей, готовых к вычислению
        queue = deque()
        # начинаем с входных вентилей
        for gate in self.gates.values():
            if gate.gate_type == GateType.INPUT:
                queue.append(gate)
        # вычисляем значения в топологическом порядке
        processed = set()
        while queue:
            gate = queue.popleft()
            
            if gate in processed:
                continue
            processed.add(gate)
            # вычисляем значение вентиля
            gate.evaluate()
            # обновляем соединения и входные значения следующих вентилей
            for conn in gate.connections:
                if conn.from_gate == gate:
                    conn.set_value(gate.output_value)
                    # обновляем входное значение следующего вентиля
                    conn.to_gate.set_input_value(conn.to_input_index, gate.output_value)
            # обновляем отображение вентиля
            gate.update_display()
            # добавляем следующие вентили в очередь
            for next_gate in graph[gate]:
                in_degree[next_gate] -= 1
                if in_degree[next_gate] == 0:
                    queue.append(next_gate)
        # собираем выходные значения
        output_values = {}
        for gate_id, output_name in self.output_gates.items():
            if gate_id in self.gates:
                gate = self.gates[gate_id]
                output_values[output_name] = gate.output_value
        return output_values

    # генерация таблицы истинности
    def generate_truth_table(self):
        # генерация таблицы истинности
        try:
            if not self.input_gates:
                messagebox.showwarning("предупреждение", "добавьте хотя бы один входной вентиль (IN)")
                return
            if not self.output_gates:
                messagebox.showwarning("предупреждение", "добавьте хотя бы один выходной вентиль (OUT)")
                return
            # получаем имена входов и выходов
            input_names = list(self.input_gates.values())
            output_names = list(self.output_gates.values())
            # генерируем все комбинации входов
            combinations = list(itertools.product([False, True], repeat=len(input_names)))
            # очищаем таблицу
            for item in self.tree.get_children():
                self.tree.delete(item)
            # настраиваем колонки
            columns = input_names + output_names
            self.tree['columns'] = columns
            self.tree['show'] = 'headings'
            # настраиваем заголовки
            for col in columns:
                self.tree.heading(col, text=col)
                # уменьшаем ширину колонок для компактности
                self.tree.column(col, width=40, anchor=tk.CENTER, minwidth=40)
            # сохраняем текущие значения входов
            saved_values = {}
            for gate_id, gate in self.gates.items():
                if gate.gate_type == GateType.INPUT:
                    saved_values[gate_id] = gate.value
            # заполняем таблицу
            for combo in combinations:
                # устанавливаем значения входных вентилей
                for i, (gate_id, input_name) in enumerate(self.input_gates.items()):
                    if gate_id in self.gates:
                        gate = self.gates[gate_id]
                        gate.value = combo[i]
                # вычисляем схему
                output_values = self.evaluate_circuit()
                # собираем выходные значения
                row_values = list(combo)
                for gate_id, output_name in self.output_gates.items():
                    if gate_id in self.gates:
                        gate = self.gates[gate_id]
                        row_values.append(gate.output_value)
                # преобразуем булевы значения в 0/1
                row_str = ['1' if val else '0' for val in row_values]
                self.tree.insert('', tk.END, values=row_str)
            # восстанавливаем исходные значения
            for gate_id, saved_value in saved_values.items():
                if gate_id in self.gates:
                    gate = self.gates[gate_id]
                    gate.set_value(saved_value)
            # восстанавливаем схему
            self.evaluate_circuit()
            self.update_status(f"таблица истинности сгенерирована: {len(combinations)} комбинаций")
        except Exception as e:
            messagebox.showerror("ошибка генерации таблицы", 
                                f"произошла ошибка при генерации таблицы истинности: {str(e)}")

    # тестирование и отображение значений
    def test_circuit(self):
        # тестирование схемы с текущими значениями входов
        try:
            if not self.input_gates:
                messagebox.showwarning("предупреждение", "добавьте хотя бы один входной вентиль")
                return
            # вычисляем схему
            output_values = self.evaluate_circuit()
            # собираем информацию
            result_text = "тестирование схемы:\n\n"
            result_text += "входные значения:\n"
            for gate_id, input_name in self.input_gates.items():
                if gate_id in self.gates:
                    gate = self.gates[gate_id]
                    result_text += f"  {input_name}: {'1' if gate.value else '0'}\n"
            result_text += "\nвыходные значения:\n"
            for gate_id, output_name in self.output_gates.items():
                if gate_id in self.gates:
                    gate = self.gates[gate_id]
                    result_text += f"  {output_name}: {'1' if gate.output_value else '0'}\n"
            messagebox.showinfo("результат тестирования", result_text)
            self.update_status("схема протестирована")
        except Exception as e:
            messagebox.showerror("ошибка тестирования", f"произошла ошибка при тестировании схемы: {str(e)}")

    def show_values(self):
        # показать текущие значения на схеме
        try:
            if not self.input_gates:
                messagebox.showwarning("предупреждение", "нет входных вентилей")
                return
            # вычисляем схему
            self.evaluate_circuit()
            # собираем информацию
            result_text = "текущие значения на схеме:\n\n"
            result_text += "входные значения:\n"
            for gate_id, input_name in self.input_gates.items():
                if gate_id in self.gates:
                    gate = self.gates[gate_id]
                    result_text += f"  {input_name}: {'1' if gate.value else '0'}\n"
            result_text += "\nзначения вентилей:\n"
            for gate in self.gates.values():
                if gate.gate_type not in [GateType.INPUT, GateType.OUTPUT]:
                    result_text += f"  {gate.label}: {'1' if gate.output_value else '0'}\n"
            result_text += "\nвыходные значения:\n"
            for gate_id, output_name in self.output_gates.items():
                if gate_id in self.gates:
                    gate = self.gates[gate_id]
                    result_text += f"  {output_name}: {'1' if gate.output_value else '0'}\n"
            # обновляем информационную панель
            self.info_label.config(text=result_text)
            self.update_status("текущие значения отображены")
        except Exception as e:
            messagebox.showerror("ошибка отображения", f"произошла ошибка при отображении значений: {str(e)}")

    def clear_all(self):
        # очистка всего холста
        for conn in self.connections:
            self.canvas.delete(conn.line)
        self.connections.clear()
        for gate in list(self.gates.values()):
            items = self.canvas.find_withtag(f"gate_{gate.id}")
            for item in items:
                self.canvas.delete(item)
        self.gates.clear()
        self.input_gates.clear()
        self.output_gates.clear()
        self.selected_gate = None
        self.next_gate_id = 1
        # очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.cancel_connection()
        self.update_status("все элементы удалены")

    # справка
    def about(self):
        # о программе
        about_text = """графический симулятор логических вентилей

программа для моделирования и тестирования
логических схем с графическим интерфейсом.

возможности:
- создание схем с помощью перетаскивания вентилей
- визуальное соединение вентилей
- установка значений входных сигналов
- генерация таблиц истинности
- сохранение и загрузка схем
- экспорт таблиц истинности

разработано для учебных целей в 2025 году"""
        
        messagebox.showinfo("о программе", about_text)
    
    def show_help(self):
        # показать справку
        help_text = """краткая справка по программе:

1. добавление вентилей:
   - используйте кнопки в левой панели для добавления вентилей
   - входные вентили (IN) - источники сигнала
   - выходные вентили (OUT) - конечные точки схемы
   - логические вентили (AND, OR, NOT и др.)

2. перемещение вентилей:
   - выделите вентиль кликом
   - перетаскивайте его мышью

3. соединение вентилей:
   - нажмите кнопку "режим соединений"
   - кликните на выходную точку (зеленая) первого вентиля
   - кликните на входную точку (синяя) второго вентиля

4. установка значений:
   - двойной клик на входном вентиле переключает его значение (0/1)
   - или используйте "установить значения входов" для групповой установки

5. таблица истинности:
   - нажмите "таблица истинности" для генерации и показа таблицы
   - таблица показывает все комбинации входных сигналов
   - используйте кнопку "скрыть/показать таблицу" для управления видимостью

6. тестирование:
   - "показать значения" - отображает текущие значения на схеме
   - "тестировать схему" - тестирует схему с текущими значениями

горячие клавиши:
ctrl+n - новая схема
ctrl+o - открыть схему
ctrl+s - сохранить схему
ctrl+a - выделить всё
del - удалить выделенное"""
        
        messagebox.showinfo("справка", help_text)

    def update_status(self, message):
        # обновление статусной строки
        self.status_bar.config(text=message)

def main():
    # основная функция
    root = tk.Tk()
    app = CircuitSimulatorGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
