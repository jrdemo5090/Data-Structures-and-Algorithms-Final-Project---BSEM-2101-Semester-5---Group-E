import contextlib
import copy
import io
import math
import tkinter as tk
from tkinter import ttk

import matplotlib

matplotlib.use("TkAgg")

import networkx as nx
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.patches import Circle

# figure1.py / figure2.py print their results on import; keep the console clean.
with contextlib.redirect_stdout(io.StringIO()):
    import figure1
    import figure2

FIGURES = {
    "Figure 1": figure1,
    "Figure 2": figure2,
}

# Exact node positions / edge label positions taken from the assignment
# figures. Coordinates are pixels on each figure's own canvas (y down).
FIG_DATA = {
    "Figure 1": {
        "size": (580, 320), "radius": 18, "style": "fig1", "spread": 1.25,
        "nodes": {
            "A": (170, 33), "B": (310, 35), "C": (447, 35),
            "D": (245, 108), "E": (370, 105),
            "F": (128, 170), "G": (203, 170), "H": (292, 170),
            "I": (370, 170), "J": (445, 170),
            "K": (248, 240), "L": (445, 240),
        },
        "edges": [
            ("A", "D", 4, (212, 60)), ("B", "D", 8, (270, 53)),
            ("B", "C", 2, (375, 48)), ("C", "E", 5, (415, 82)),
            ("C", "J", 10, (467, 103)), ("D", "F", 6, (177, 128)),
            ("D", "G", 3, (205, 142)), ("D", "K", 6, (232, 152)),
            ("D", "H", 9, (279, 137)), ("E", "H", 4, (317, 130)),
            ("E", "I", 9, (352, 142)), ("E", "J", 2, (420, 132)),
            ("F", "G", 1, (170, 162)), ("F", "K", 7, (162, 188)),
            ("G", "K", 4, (205, 208)), ("H", "I", 3, (326, 183)),
            ("H", "K", 6, (284, 218)), ("I", "J", 7, (402, 183)),
            ("J", "L", 1, (458, 213)),
        ],
        "rotated": {},
    },
    "Figure 2": {
        "size": (560, 320), "radius": 14, "style": "fig1", "spread": 1.25,
        "nodes": {
            "A": (187, 37), "B": (290, 37), "C": (403, 43),
            "D": (247, 105), "E": (322, 112), "F": (455, 110),
            "G": (318, 177), "H": (390, 177),
            "I": (262, 248), "J": (410, 252),
        },
        "edges": [
            ("A", "B", 2, (243, 31)), ("B", "C", 3, (352, 33)),
            ("A", "D", 15, (228, 67)), ("B", "D", 5, (265, 67)),
            ("B", "E", 17, (308, 72)), ("C", "E", 12, (357, 73)),
            ("C", "F", 18, (428, 78)), ("D", "E", 4, (284, 98)),
            ("E", "F", 13, (372, 102)), ("D", "G", 6, (274, 146)),
            ("E", "G", 11, (311, 141)), ("E", "H", 7, (363, 141)),
            ("F", "H", 14, (437, 152)), ("A", "I", 9, (205, 155)),
            ("G", "H", 19, (354, 172)), ("G", "I", 8, (288, 210)),
            ("G", "J", 1, (371, 215)), ("H", "J", 16, (416, 217)),
            ("I", "J", 1, (335, 251)),
        ],
        "rotated": {("C", "F"): -50},
    },
}

BG = "#eef1f6"
PANEL = "#ffffff"
BORDER = "#e2e6ee"
TEXT = "#1f2a44"
SUBTLE = "#7a8699"
ACCENT = "#2f6fed"
PATH_COLOR = "#e8590c"
EDGE_COLOR = "#8b98ad"
EDGE_DIM = "#d3dae6"
NODE_COLOR = "#2f6fed"
NODE_EDGE = "#1d4fc4"
NODE_DIM = "#dbe3f0"
NODE_DIM_EDGE = "#b7c2d8"
NODE_DIM_LETTER = "#5a6a85"

VISITED_BG = "#16A34A"
VISITED_EDGE = "#14532D"
CURRENT_BG = "#EA580C"
CURRENT_EDGE = "#9A3412"
SELECTED_BG = "#7C3AED"
SELECTED_EDGE = "#5B21B6"
SELECTED_NEIGHBOR_BG = "#EDE9FE"
REACHED_BG = "#FEF3C7"
REACHED_EDGE = "#F59E0B"
REACHED_LETTER = "#92400E"
UNREACHED_BG = "#f3f4f6"
UNREACHED_EDGE = "#9ca3af"


class DijkstraApp:
    def __init__(self, root, on_back=None):
        self.on_back = on_back
        self.root = root
        self.root.title("Dijkstra's Algorithm — Manual Practice")
        self.root.geometry("1420x840")
        self.root.minsize(1200, 740)
        self.root.configure(bg=BG)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # Pre-build one NetworkX graph per figure and spread the tuned
        # coordinates outward so edges and weight labels stay readable.
        self.nx_graphs = {}
        self.positions = {}
        self.render = {}
        for name, mod in FIGURES.items():
            g = nx.Graph()
            g.add_nodes_from(mod.vertices)
            for u, v, w in mod.edges:
                g.add_edge(u, v, weight=w)
            self.nx_graphs[name] = g
            self.render[name] = self._spread_fig(name)
            self.positions[name] = self.render[name]["nodes"]

        self.figure_var = tk.StringVar(value="Figure 1")
        self.start_var = tk.StringVar(value="A")
        self.feedback_var = tk.StringVar(value="")

        self.distances = None
        self.previous = None
        self.selected_dest = None
        self.path_nodes = []
        self.path_edges = set()
        self.matrix_window = None

        self._init_manual_state()

        self._build_styles()
        self._build_header()
        self._build_body()
        self._build_statusbar()

        self._on_figure_change()
        self._set_status("Ready — choose a figure and start the exercise.")

    # ------------------------------------------------------------------ UI

    def _init_manual_state(self):
        self.exercise_active = False
        self.completed = False
        self.phase = "idle"  # idle/select_vertex/select_neighbors/review/complete
        self.distances = None
        self.previous = None
        self.visited = set()
        self.current_vertex = None
        self.selected_neighbors = set()
        self.examined_neighbors = {}
        self.pending_calculations = []
        self.history = []
        self.undo_stack = []

    def _build_styles(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", padding=4)
        style.configure("Accent.TButton", background=ACCENT, foreground="white",
                        font=("Segoe UI", 10, "bold"), padding=(12, 7))
        style.map("Accent.TButton",
                  background=[("active", "#1d4fc4"), ("disabled", "#9db9f2")])
        style.configure("TButton", padding=(12, 7))
        style.configure("Panel.TLabelframe.Label", font=("Segoe UI", 10, "bold"),
                        foreground=TEXT)
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=26,
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#e9edf3", foreground=TEXT)
        style.map("Treeview", background=[("selected", "#cfe0ff")],
                  foreground=[("selected", TEXT)])

    def _build_header(self):
        header = tk.Frame(self.root, bg=PANEL, highlightthickness=1,
                          highlightbackground=BORDER)
        header.pack(side="top", fill="x")
        inner = tk.Frame(header, bg=PANEL)
        inner.pack(fill="x", padx=18, pady=12)
        tk.Label(inner, text="Dijkstra's Algorithm — Manual Practice",
                 bg=PANEL, fg=TEXT, font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(inner,
                 text="You choose every vertex and neighbour; the GUI validates, calculates and explains.",
                 bg=PANEL, fg=SUBTLE, font=("Segoe UI", 10)).pack(anchor="w")

    def _build_body(self):
        body = tk.Frame(self.root, bg=BG)
        body.pack(side="top", fill="both", expand=True)

        self._build_control_panel(body)
        self._build_graph_panel(body)
        self._build_side_panel(body)

    def _panel(self, parent, **kw):
        return tk.Frame(parent, bg=PANEL, highlightthickness=1,
                        highlightbackground=BORDER, **kw)

    def _build_control_panel(self, body):
        panel = self._panel(body, width=235)
        panel.pack(side="left", fill="y", padx=(10, 0), pady=10)
        panel.pack_propagate(False)

        inner = tk.Frame(panel, bg=PANEL)
        inner.pack(fill="both", expand=True, padx=14, pady=14)

        tk.Label(inner, text="Controls", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 12))

        tk.Label(inner, text="Figure", bg=PANEL, fg=SUBTLE,
                 font=("Segoe UI", 9)).pack(anchor="w")
        self.figure_box = ttk.Combobox(inner, textvariable=self.figure_var,
                                       values=list(FIGURES), state="readonly",
                                       width=20)
        self.figure_box.pack(fill="x", pady=(2, 10))
        self.figure_box.bind("<<ComboboxSelected>>", self._on_figure_change)

        tk.Label(inner, text="Starting Vertex", bg=PANEL, fg=SUBTLE,
                 font=("Segoe UI", 9)).pack(anchor="w")
        self.start_box = ttk.Combobox(inner, textvariable=self.start_var,
                                      values=["A"], state="readonly", width=20)
        self.start_box.pack(fill="x", pady=(2, 10))

        ttk.Button(inner, text="Start Exercise", style="Accent.TButton",
                   command=self._start_exercise).pack(fill="x", pady=(4, 6))
        ttk.Button(inner, text="Restart Exercise",
                   command=self._start_exercise).pack(fill="x", pady=(0, 6))
        self.undo_button = ttk.Button(inner, text="Undo Previous Step",
                                      command=self._undo_step)
        self.undo_button.pack(fill="x", pady=(0, 6))
        ttk.Button(inner, text="View Adjacency Matrix",
                   command=self.show_matrix).pack(fill="x", pady=(0, 8))
        if self.on_back is not None:
            ttk.Button(inner, text="← Back to Dashboard",
                       command=self._go_back).pack(fill="x", pady=(8, 0))

        hint = ("Manual mode: click a vertex on the graph or in the distance "
                "table. The GUI validates your choice, shows calculations and "
                "updates the table only when you confirm.")
        tk.Label(inner, text=hint, bg=PANEL, fg=SUBTLE,
                 font=("Segoe UI", 8), wraplength=190,
                 justify="left").pack(anchor="w", pady=(16, 0))

    def _build_graph_panel(self, body):
        panel = self._panel(body)
        panel.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        self.exercise_panel = self._panel(panel)
        self.exercise_panel.pack(side="bottom", fill="x", padx=10, pady=(0, 10))
        self._build_exercise_panel(self.exercise_panel)

        fig = Figure(figsize=(7.4, 5.2), dpi=100)
        self.ax = fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(fig, master=panel)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10,
                                         pady=(10, 0))
        self.canvas.mpl_connect("button_press_event", self._on_click)

    def _build_exercise_panel(self, panel):
        top = tk.Frame(panel, bg=PANEL)
        top.pack(fill="x", padx=12, pady=(10, 4))

        self.phase_label = tk.Label(top, text="Ready", bg=PANEL, fg=TEXT,
                                    font=("Segoe UI", 11, "bold"))
        self.phase_label.pack(side="left")

        self.current_label = tk.Label(top, text="", bg=PANEL, fg=ACCENT,
                                      font=("Segoe UI", 10, "bold"))
        self.current_label.pack(side="right")

        self.instruction_label = tk.Label(
            panel, text="", bg=PANEL, fg=SUBTLE, font=("Segoe UI", 9),
            wraplength=760, justify="left")
        self.instruction_label.pack(anchor="w", padx=12)

        self.feedback_label = tk.Label(
            panel, textvariable=self.feedback_var, bg=PANEL, fg=TEXT,
            font=("Segoe UI", 9, "bold"), wraplength=760, justify="left")
        self.feedback_label.pack(anchor="w", padx=12, pady=(2, 6))

        self.neighbor_area = tk.Frame(panel, bg=PANEL)
        self.neighbor_area.pack(fill="x", padx=12, pady=(0, 10))

        self.neighbor_buttons_frame = tk.Frame(self.neighbor_area, bg=PANEL)
        self.neighbor_buttons_frame.pack(fill="x")

        neighbor_actions = tk.Frame(self.neighbor_area, bg=PANEL)
        neighbor_actions.pack(fill="x", pady=(6, 0))
        self.select_all_button = tk.Button(
            neighbor_actions, text="Select All Neighbours", bg="#DBEAFE",
            fg=TEXT, relief="flat", padx=10, pady=5, cursor="hand2",
            command=self._select_all_neighbors)
        self.select_all_button.pack(side="left", padx=(0, 6))
        self.clear_neighbors_button = tk.Button(
            neighbor_actions, text="Clear Selection", bg="#F3F4F6",
            fg=TEXT, relief="flat", padx=10, pady=5, cursor="hand2",
            command=self._clear_neighbors)
        self.clear_neighbors_button.pack(side="left", padx=(0, 6))
        self.review_button = tk.Button(
            neighbor_actions, text="Review Calculations", bg=ACCENT,
            fg="white", relief="flat", padx=10, pady=5, cursor="hand2",
            command=self._review_calculations)
        self.review_button.pack(side="left")

        self.calc_area = tk.Frame(panel, bg=PANEL)

        calc_top = tk.Frame(self.calc_area, bg=PANEL)
        calc_top.pack(fill="x", pady=(0, 6))
        tk.Label(calc_top, text="Distance Calculations", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(side="left")

        cols = ("neighbor", "weight", "calculation", "existing",
                "candidate", "result")
        self.calc_tree = ttk.Treeview(self.calc_area, columns=cols,
                                      show="headings", height=4)
        self.calc_tree.heading("neighbor", text="Neighbour")
        self.calc_tree.heading("weight", text="Weight")
        self.calc_tree.heading("calculation", text="Calculation")
        self.calc_tree.heading("existing", text="Existing")
        self.calc_tree.heading("candidate", text="Candidate")
        self.calc_tree.heading("result", text="Result")
        self.calc_tree.column("neighbor", width=70, anchor="center")
        self.calc_tree.column("weight", width=60, anchor="center")
        self.calc_tree.column("calculation", width=110, anchor="center")
        self.calc_tree.column("existing", width=80, anchor="center")
        self.calc_tree.column("candidate", width=80, anchor="center")
        self.calc_tree.column("result", width=110, anchor="center")
        self.calc_tree.pack(fill="x")

        calc_actions = tk.Frame(self.calc_area, bg=PANEL)
        calc_actions.pack(fill="x", pady=(6, 0))
        tk.Button(calc_actions, text="← Back to Neighbours", bg="#F3F4F6",
                  fg=TEXT, relief="flat", padx=10, pady=5, cursor="hand2",
                  command=self._back_to_neighbors).pack(side="left", padx=(0, 6))
        tk.Button(calc_actions, text="Apply Distance Updates", bg="#16A34A",
                  fg="white", relief="flat", padx=10, pady=5,
                  cursor="hand2", command=self._apply_updates).pack(side="left")

        self.neighbor_buttons = {}

    def _build_side_panel(self, body):
        panel = self._panel(body, width=390)
        panel.pack(side="left", fill="y", padx=(0, 10), pady=10)
        panel.pack_propagate(False)

        inner = tk.Frame(panel, bg=PANEL)
        inner.pack(fill="both", expand=True, padx=12, pady=12)

        tk.Label(inner, text="Distance Table", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Label(inner, text="Green = visited • Blue = reached • Grey = unreached",
                 bg=PANEL, fg=SUBTLE, font=("Segoe UI", 8),
                 wraplength=350, justify="left").pack(anchor="w", pady=(0, 8))

        cols = ("vertex", "distance", "status")
        self.distance_tree = ttk.Treeview(inner, columns=cols, show="headings",
                                          selectmode="browse", height=12)
        self.distance_tree.heading("vertex", text="Vertex")
        self.distance_tree.heading("distance", text="Distance")
        self.distance_tree.heading("status", text="Status")
        self.distance_tree.column("vertex", width=70, anchor="center",
                                  stretch=False)
        self.distance_tree.column("distance", width=110, anchor="center",
                                  stretch=False)
        self.distance_tree.column("status", width=150, anchor="center")
        self.distance_tree.pack(fill="x")
        self.distance_tree.tag_configure("visited", background="#DCFCE7",
                                         foreground="#166534")
        self.distance_tree.tag_configure("reached", background="#DBEAFE",
                                         foreground="#1E40AF")
        self.distance_tree.tag_configure("unreached", background="#F3F4F6",
                                         foreground="#6B7280")
        self.distance_tree.tag_configure("ready", background="white",
                                         foreground=SUBTLE)
        self.distance_tree.bind("<<TreeviewSelect>>", self._on_distance_select)

        notebook = ttk.Notebook(inner)
        notebook.pack(fill="both", expand=True, pady=(10, 0))

        history_tab = tk.Frame(notebook, bg=PANEL)
        notebook.add(history_tab, text="History")
        self.history_text = tk.Text(history_tab, wrap="word", height=8,
                                    bg="white", fg=TEXT,
                                    font=("Consolas", 9), relief="flat",
                                    highlightthickness=1,
                                    highlightbackground=BORDER)
        self.history_text.pack(fill="both", expand=True, padx=4, pady=4)

        results_tab = tk.Frame(notebook, bg=PANEL)
        notebook.add(results_tab, text="Final Results")
        result_cols = ("destination", "distance", "path")
        self.final_tree = ttk.Treeview(results_tab, columns=result_cols,
                                       show="headings", selectmode="browse")
        self.final_tree.heading("destination", text="Destination")
        self.final_tree.heading("distance", text="Shortest Distance")
        self.final_tree.heading("path", text="Shortest Path")
        self.final_tree.column("destination", width=80, anchor="center",
                               stretch=False)
        self.final_tree.column("distance", width=110, anchor="center",
                               stretch=False)
        self.final_tree.column("path", width=220, anchor="w")
        self.final_tree.pack(fill="both", expand=True, padx=4, pady=4)
        self.final_tree.bind("<<TreeviewSelect>>", self._on_final_select)

        self.route_label = tk.Label(results_tab, text="", bg=PANEL, fg=TEXT,
                                    font=("Segoe UI", 9), wraplength=350,
                                    justify="left")
        self.route_label.pack(anchor="w", padx=4, pady=(0, 4))

    def _build_statusbar(self):
        self.status_var = tk.StringVar(value="")
        bar = tk.Frame(self.root, bg="#dde3ec", height=26)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)
        tk.Label(bar, textvariable=self.status_var, bg="#dde3ec", fg=SUBTLE,
                 font=("Segoe UI", 9), anchor="w").pack(side="left", padx=12)

    # ------------------------------------------------------------- helpers

    def _set_status(self, msg):
        self.status_var.set(msg)

    def _feedback(self, msg):
        self.feedback_var.set(msg)
        self._set_status(msg)

    def current_module(self):
        return FIGURES[self.figure_var.get()]

    def _spread_fig(self, name):
        d = FIG_DATA[name]
        s = d.get("spread", 1.0)
        nodes = {v: (float(x), float(y)) for v, (x, y) in d["nodes"].items()}
        edges = [(u, v, w, (float(lx), float(ly)))
                 for u, v, w, (lx, ly) in d["edges"]]

        # Spread about the bounding-box centre of the node positions.
        xs = [p[0] for p in nodes.values()]
        ys = [p[1] for p in nodes.values()]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2

        def t(p):
            return (cx + (p[0] - cx) * s, cy + (p[1] - cy) * s)

        nodes = {v: t(p) for v, p in nodes.items()}
        edges = [(u, v, w, t(lp)) for u, v, w, lp in edges]

        # Grow the canvas so spread nodes/labels plus radius fit inside.
        pad = d["radius"] + 14
        allx = [p[0] for p in nodes.values()] + [e[3][0] for e in edges]
        ally = [p[1] for p in nodes.values()] + [e[3][1] for e in edges]
        minx, miny = min(allx) - pad, min(ally) - pad
        maxx, maxy = max(allx) + pad, max(ally) + pad
        dx, dy = -minx + pad, -miny + pad  # shift so nothing is clipped

        def shift(p):
            return (p[0] + dx, p[1] + dy)

        nodes = {v: shift(p) for v, p in nodes.items()}
        edges = [(u, v, w, shift(lp)) for u, v, w, lp in edges]
        size = (int(maxx + dx + pad), int(maxy + dy + pad))

        return {
            "size": size, "radius": d["radius"], "style": d["style"],
            "nodes": nodes, "edges": edges, "rotated": d["rotated"],
        }

    def _vertex_path(self, dest):
        """Reconstruct start -> dest vertex list using previous pointers."""
        path = []
        v = dest
        while v is not None:
            path.append(v)
            v = self.previous.get(v)
        path.reverse()
        return path

    @staticmethod
    def _is_inf(value):
        return value is None or math.isinf(value)

    def _distance_text(self, value):
        if self._is_inf(value):
            return "∞"
        if float(value).is_integer():
            return str(int(value))
        return str(value)

    def _neighbors_of(self, vertex):
        return list(self.current_module().graph.get(vertex, []))

    def _remaining_neighbors(self, vertex):
        examined = self.examined_neighbors.get(vertex, set())
        return [(n, w) for n, w in self._neighbors_of(vertex) if n not in examined]

    def _no_unvisited_finite(self):
        if self.distances is None:
            return False
        mod = self.current_module()
        return not any(
            v not in self.visited and not self._is_inf(self.distances.get(v))
            for v in mod.vertices
        )

    # ------------------------------------------------------- manual state

    def _snapshot(self):
        return {
            "figure": self.figure_var.get(),
            "distances": copy.deepcopy(self.distances),
            "previous": copy.deepcopy(self.previous),
            "visited": set(self.visited),
            "current_vertex": self.current_vertex,
            "phase": self.phase,
            "selected_neighbors": set(self.selected_neighbors),
            "examined_neighbors": copy.deepcopy(self.examined_neighbors),
            "pending_calculations": copy.deepcopy(self.pending_calculations),
            "history": list(self.history),
            "completed": self.completed,
            "exercise_active": self.exercise_active,
        }

    def _restore_snapshot(self, snap):
        self.distances = copy.deepcopy(snap["distances"])
        self.previous = copy.deepcopy(snap["previous"])
        self.visited = set(snap["visited"])
        self.current_vertex = snap["current_vertex"]
        self.phase = snap["phase"]
        self.selected_neighbors = set(snap["selected_neighbors"])
        self.examined_neighbors = copy.deepcopy(snap["examined_neighbors"])
        self.pending_calculations = copy.deepcopy(snap["pending_calculations"])
        self.history = list(snap["history"])
        self.completed = snap["completed"]
        self.exercise_active = snap["exercise_active"]
        self.selected_dest = None
        self.path_nodes = []
        self.path_edges = set()

    def _start_exercise(self):
        mod = self.current_module()
        self._init_manual_state()
        self.exercise_active = True
        self.phase = "select_vertex"
        self.distances = {v: math.inf for v in mod.vertices}
        self.previous = {v: None for v in mod.vertices}
        self.distances[self.start_var.get()] = 0
        self.history.append(f"Exercise started from {self.start_var.get()}.")
        self._feedback("Exercise started. Select vertex A to begin.")
        self._refresh_all()

    def _validate_next_vertex(self, vertex):
        mod = self.current_module()
        if vertex not in mod.vertices:
            return False, f"{vertex} is not a vertex in {self.figure_var.get()}."
        if vertex in self.visited:
            return False, f"{vertex} has already been visited."

        distance = self.distances.get(vertex, math.inf)
        if self._is_inf(distance):
            return False, (f"{vertex} has not received a distance yet (∞). "
                           "Choose an unvisited vertex with a finite distance.")

        candidates = [
            (self.distances[v], v)
            for v in mod.vertices
            if v not in self.visited and not self._is_inf(self.distances.get(v))
        ]
        if not candidates:
            return False, "No unvisited vertices with finite distances remain."

        best_distance = min(d for d, _ in candidates)
        if distance == best_distance:
            return True, ""

        best_vertex = sorted(v for d, v in candidates if d == best_distance)[0]
        return False, (f"Not quite. {best_vertex} has a smaller tentative "
                       f"distance ({self._distance_text(best_distance)}) than "
                       f"{vertex} ({self._distance_text(distance)}).")

    def _begin_vertex_visit(self, vertex):
        distance = self.distances[vertex]
        self.undo_stack.append(self._snapshot())
        self.visited.add(vertex)
        self.current_vertex = vertex
        self.examined_neighbors[vertex] = set()
        self.selected_neighbors = set()
        self.pending_calculations = []
        self.history.append(
            f"Visited {vertex} (distance {self._distance_text(distance)}).")

        remaining = self._remaining_neighbors(vertex)
        if remaining:
            self.phase = "select_neighbors"
            self._feedback(
                f"Correct! {vertex} is the unvisited vertex with the smallest "
                f"tentative distance. Select its neighbours to examine.")
        else:
            self._after_vertex_neighbors(vertex)
        self._refresh_all()

    def _select_next_vertex(self, vertex):
        if not self.exercise_active:
            self._feedback("Start the exercise first.")
            return
        if self.phase == "complete":
            self._highlight_final_path(vertex)
            return
        if self.phase != "select_vertex":
            self._feedback("Finish the current neighbour step before choosing "
                           "the next vertex.")
            return

        ok, message = self._validate_next_vertex(vertex)
        if not ok:
            self._feedback(message)
            return
        self._begin_vertex_visit(vertex)

    def _toggle_neighbor(self, neighbor, button=None):
        if not self.exercise_active or self.phase != "select_neighbors" \
                or self.current_vertex is None:
            return

        current = self.current_vertex
        neighbor_map = {n: w for n, w in self._neighbors_of(current)}
        if neighbor not in neighbor_map:
            self._feedback(
                f"{neighbor} is not directly connected to the current vertex "
                f"{current}.")
            return
        if neighbor in self.examined_neighbors.get(current, set()):
            self._feedback(f"{neighbor} has already been examined for {current}.")
            return

        if neighbor in self.selected_neighbors:
            self.selected_neighbors.remove(neighbor)
            self._feedback(f"Removed {neighbor} from the selection.")
        else:
            self.selected_neighbors.add(neighbor)
            weight = neighbor_map[neighbor]
            self._feedback(f"Selected {neighbor} (weight {weight}). "
                           "Review the calculations when ready.")

        self._paint_neighbor_buttons()
        self._update_neighbor_action_states()
        self.draw_graph()

    def _paint_neighbor_buttons(self):
        for neighbor, button in self.neighbor_buttons.items():
            selected = neighbor in self.selected_neighbors
            button.configure(
                bg=SELECTED_NEIGHBOR_BG if selected else PANEL,
                fg=SELECTED_EDGE if selected else TEXT,
            )

    def _update_neighbor_action_states(self):
        remaining = self._remaining_neighbors(self.current_vertex) \
            if self.current_vertex else []
        has_selection = bool(self.selected_neighbors)
        self.review_button.configure(
            state=tk.NORMAL if has_selection else tk.DISABLED)
        self.select_all_button.configure(
            state=tk.NORMAL if remaining else tk.DISABLED)
        self.clear_neighbors_button.configure(
            state=tk.NORMAL if has_selection else tk.DISABLED)

    def _populate_neighbor_buttons(self):
        for child in self.neighbor_buttons_frame.winfo_children():
            child.destroy()
        self.neighbor_buttons = {}

        if self.current_vertex is None:
            return
        for neighbor, weight in self._remaining_neighbors(self.current_vertex):
            button = tk.Button(
                self.neighbor_buttons_frame,
                text=f"{neighbor}  ·  weight {weight}",
                bg=PANEL, fg=TEXT, relief="flat", padx=10, pady=6,
                font=("Segoe UI", 10, "bold"), cursor="hand2")
            button.configure(
                command=lambda n=neighbor, b=button: self._toggle_neighbor(n, b))
            button.pack(side="left", padx=(0, 6), pady=2)
            self.neighbor_buttons[neighbor] = button

        self._paint_neighbor_buttons()
        self._update_neighbor_action_states()

    def _select_all_neighbors(self):
        if self.phase != "select_neighbors" or self.current_vertex is None:
            return
        remaining = self._remaining_neighbors(self.current_vertex)
        self.selected_neighbors = {n for n, _ in remaining}
        self._paint_neighbor_buttons()
        self._update_neighbor_action_states()
        self.draw_graph()
        self._feedback(f"Selected all remaining neighbours of "
                       f"{self.current_vertex}. Review the calculations.")

    def _clear_neighbors(self):
        if self.phase != "select_neighbors":
            return
        self.selected_neighbors.clear()
        self._paint_neighbor_buttons()
        self._update_neighbor_action_states()
        self.draw_graph()
        self._feedback("Neighbour selection cleared.")

    def _review_calculations(self):
        if self.phase != "select_neighbors" or self.current_vertex is None:
            return
        if not self.selected_neighbors:
            self._feedback("Select at least one neighbour first.")
            return

        current = self.current_vertex
        current_distance = self.distances[current]
        remaining = {n: w for n, w in self._remaining_neighbors(current)}
        chosen = [n for n in remaining if n in self.selected_neighbors]
        if not chosen:
            self._feedback("The selected neighbours are no longer available. "
                           "Please select again.")
            self.selected_neighbors.clear()
            self._refresh_exercise_panel()
            return

        self.pending_calculations = []
        for neighbor in chosen:
            weight = remaining[neighbor]
            candidate = current_distance + weight
            existing = self.distances.get(neighbor, math.inf)
            if neighbor in self.visited:
                result = "Retain (visited)"
            elif candidate < existing:
                result = "Update"
            else:
                result = "Retain"
            self.pending_calculations.append({
                "neighbor": neighbor,
                "weight": weight,
                "current_distance": current_distance,
                "candidate": candidate,
                "existing": existing,
                "result": result,
            })

        self.calc_tree.delete(*self.calc_tree.get_children())
        for calc in self.pending_calculations:
            calculation = (f"{self._distance_text(calc['current_distance'])} "
                           f"+ {calc['weight']}")
            self.calc_tree.insert(
                "", "end",
                values=(calc["neighbor"], calc["weight"], calculation,
                        self._distance_text(calc["existing"]),
                        self._distance_text(calc["candidate"]),
                        calc["result"]))

        self.phase = "review_calculations"
        self._feedback("Review the calculations, then apply the distance "
                       "updates or go back to adjust the neighbours.")
        self._refresh_exercise_panel()

    def _back_to_neighbors(self):
        if self.phase != "review_calculations":
            return
        self.phase = "select_neighbors"
        self.pending_calculations = []
        self._feedback("Adjust the neighbour selection, then review again.")
        self._refresh_exercise_panel()

    def _apply_updates(self):
        if self.phase != "review_calculations" or not self.pending_calculations:
            return

        current = self.current_vertex
        updates = 0
        retains = 0

        for calc in self.pending_calculations:
            neighbor = calc["neighbor"]
            candidate = calc["candidate"]
            existing = self.distances.get(neighbor, math.inf)
            old_text = self._distance_text(existing)
            calculation = (f"{self._distance_text(calc['current_distance'])} "
                           f"+ {calc['weight']}")

            if calc["result"] == "Update":
                self.distances[neighbor] = candidate
                self.previous[neighbor] = current
                updates += 1
                self.history.append(
                    f"{current} -> {neighbor}: {old_text} via "
                    f"{calculation} = {self._distance_text(candidate)}. "
                    "Distance updated! A shorter route has been found.")
            else:
                retains += 1
                if neighbor in self.visited:
                    reason = "the neighbour is already visited"
                else:
                    reason = "the new route is not shorter"
                self.history.append(
                    f"{current} -> {neighbor}: kept {old_text}; candidate "
                    f"{self._distance_text(candidate)} via {calculation}. "
                    f"Existing distance retained because {reason}.")

            self.examined_neighbors[current].add(neighbor)

        self.pending_calculations = []
        self.selected_neighbors = set()

        if updates and retains:
            summary = (f"Applied updates: {updates} shorter route(s) found, "
                       f"{retains} existing distance(s) retained.")
        elif updates:
            summary = "Distance updated! A shorter route has been found."
        else:
            summary = "Existing distances retained; no shorter routes found."
        self.history.append(summary)

        self._after_vertex_neighbors(current)
        if self.phase == "select_vertex":
            self._feedback(summary + " Select the next vertex with the smallest "
                           "tentative distance.")
        elif self.phase == "select_neighbors":
            remaining = self._remaining_neighbors(self.current_vertex)
            names = ", ".join(n for n, _ in remaining)
            self._feedback(summary + f" Continue examining neighbours of "
                           f"{self.current_vertex}: {names}.")
        self._refresh_all()

    def _after_vertex_neighbors(self, vertex):
        remaining = self._remaining_neighbors(vertex)
        if remaining:
            self.current_vertex = vertex
            self.phase = "select_neighbors"
            self.selected_neighbors = set()
            self.pending_calculations = []
            names = ", ".join(n for n, _ in remaining)
            self._feedback(f"Continue examining neighbours of {vertex}: "
                           f"{names}.")
            return

        self.history.append(f"Finished examining neighbours of {vertex}.")
        self.current_vertex = None
        self.phase = "select_vertex"
        self.selected_neighbors = set()
        self.pending_calculations = []

        if self._no_unvisited_finite():
            self._complete_exercise()
        else:
            self._feedback("Select the next vertex with the smallest tentative "
                           "distance.")

    def _complete_exercise(self):
        self.exercise_active = True
        self.completed = True
        self.phase = "complete"
        self.current_vertex = None
        self.selected_neighbors = set()
        self.pending_calculations = []
        self.history.append("Exercise completed. Final shortest distances are "
                            "shown in the Final Results tab.")
        self._populate_final_results()
        self._feedback("Exercise complete! All reachable vertices have been "
                       "processed.")

    def _populate_final_results(self):
        self.final_tree.delete(*self.final_tree.get_children())
        if not self.completed or self.distances is None or self.previous is None:
            self.route_label.config(text="")
            return
        mod = self.current_module()
        for vertex in mod.vertices:
            distance = self.distances.get(vertex, math.inf)
            if self._is_inf(distance):
                distance_text = "∞"
                path_text = "Unreachable"
            else:
                distance_text = self._distance_text(distance)
                path_text = " → ".join(self._vertex_path(vertex))
            self.final_tree.insert("", "end", iid=vertex,
                                   values=(vertex, distance_text, path_text))
        self.route_label.config(text="")

    def _highlight_final_path(self, vertex):
        if not self.exercise_active or self.phase != "complete" \
                or self.distances is None:
            return
        mod = self.current_module()
        if vertex not in mod.vertices:
            return

        self.selected_dest = vertex
        distance = self.distances.get(vertex, math.inf)
        if self._is_inf(distance):
            self.path_nodes = []
            self.path_edges = set()
            self.route_label.config(text=f"{vertex} is unreachable from A.")
            self._feedback(f"{vertex} is unreachable from A.")
        else:
            self.path_nodes = self._vertex_path(vertex)
            self.path_edges = {
                frozenset((a, b))
                for a, b in zip(self.path_nodes, self.path_nodes[1:])
            }
            path_text = " → ".join(self.path_nodes)
            self.route_label.config(
                text=f"Shortest path to {vertex}: {path_text}\n"
                     f"Total distance: {self._distance_text(distance)}")
            self._feedback(f"Highlighted shortest path to {vertex}: {path_text}")
        self.draw_graph()
        if self.final_tree.exists(vertex):
            self.final_tree.selection_set(vertex)
            self.final_tree.see(vertex)

    def _undo_step(self):
        if not self.undo_stack:
            self._feedback("Nothing to undo.")
            return
        snap = self.undo_stack.pop()
        self._restore_snapshot(snap)
        self._feedback("Undo complete — returned to the previous step.")
        self._refresh_all()

    # ------------------------------------------------------------- actions

    def _go_back(self):
        if self.on_back is not None:
            self.on_back()
        else:
            self.root.destroy()

    def _on_close(self):
        self._go_back()

    # ------------------------------------------------------------ graph UI

    def draw_graph(self):
        ax = self.ax
        ax.clear()
        name = self.figure_var.get()
        data = self.render[name]
        pos = data["nodes"]
        w_px, h_px = data["size"]
        radius = data["radius"]
        is_fig1 = data["style"] == "fig1"

        has_selection = self.selected_dest is not None and self.phase == "complete"
        path_nodes = set(self.path_nodes)
        visited = set(self.visited)
        current = self.current_vertex
        selected_neighbors = set(self.selected_neighbors)

        # ---- edges (drawn first, nodes on top) ----
        for u, v, w, (lx, ly) in data["edges"]:
            x1, y1 = pos[u]
            x2, y2 = pos[v]
            key = frozenset((u, v))
            on_path = has_selection and key in self.path_edges
            incident_selected = (
                not has_selection and current is not None
                and ((u == current and v in selected_neighbors)
                     or (v == current and u in selected_neighbors))
            )
            if on_path:
                color, lw = PATH_COLOR, 4.5 if is_fig1 else 2.6
            elif has_selection:
                color, lw = ("#c9c9c9" if is_fig1 else "#d3dae6"), \
                    (3.0 if is_fig1 else 1.2)
            elif incident_selected:
                color, lw = SELECTED_EDGE, 3.4 if is_fig1 else 2.2
            else:
                color, lw = ("#8a8a8a" if is_fig1 else "#333333"), \
                    (3.6 if is_fig1 else 1.0)
            ax.plot([x1, x2], [y1, y2], color=color, lw=lw, zorder=2,
                    solid_capstyle="round")
            if is_fig1 and not on_path and not incident_selected:
                ax.plot([x1, x2], [y1, y2], color="#d8d8d8", lw=0.8,
                        zorder=3, solid_capstyle="round")
            # weight label at its tuned position
            rot = data["rotated"].get((u, v), 0)
            if has_selection and not on_path:
                tcolor = "#9aa3b2"
            elif incident_selected:
                tcolor = SELECTED_EDGE
            else:
                tcolor = "#111111"
            ax.text(lx, ly, str(w), fontsize=(14 if is_fig1 else 10),
                    ha="center", va="center", color=tcolor, zorder=4,
                    fontweight="bold", rotation=rot)

        # ---- nodes ----
        for v in FIGURES[name].vertices:
            x, y = pos[v]
            on_path = has_selection and v in path_nodes
            if has_selection:
                if on_path:
                    fc, ec, lc = PATH_COLOR, "#c23c07", "white"
                elif is_fig1:
                    fc, ec, lc = "#e9edf3", "#b7c2d8", "#8a94a8"
                else:
                    fc, ec, lc = "#eef1f6", "#b7c2d8", "#8a94a8"
            elif v in visited:
                fc, ec, lc = VISITED_BG, VISITED_EDGE, "white"
            elif v == current:
                fc, ec, lc = CURRENT_BG, CURRENT_EDGE, "white"
            elif v in selected_neighbors:
                fc, ec, lc = SELECTED_BG, SELECTED_EDGE, "white"
            elif self.exercise_active and self.distances is not None \
                    and not self._is_inf(self.distances.get(v)):
                fc, ec, lc = REACHED_BG, REACHED_EDGE, REACHED_LETTER
            elif is_fig1:
                fc, ec, lc = "#d9d9d9", "#333333", "#111111"
            else:
                fc, ec, lc = "white", "#111111", "#111111"
            ax.add_patch(Circle((x, y), radius, facecolor=fc, edgecolor=ec,
                                linewidth=1.5 if not is_fig1 else 1.0,
                                zorder=5))
            ax.text(x, y, v, ha="center", va="center",
                    fontsize=(15 if is_fig1 else 12), fontweight="bold",
                    color=lc, zorder=6)

        ax.set_xlim(-8, w_px + 8)
        ax.set_ylim(h_px + 8, -8)
        ax.set_aspect("equal")
        ax.axis("off")
        self.canvas.draw_idle()

    # ------------------------------------------------------------- events

    def _on_click(self, event):
        if event.inaxes is not self.ax or event.xdata is None:
            return
        name = self.figure_var.get()
        pos = self.positions[name]
        x, y = event.xdata, event.ydata
        # Hit-test against node centres (pixel coordinates).
        best, best_d = None, 30
        for v, (vx, vy) in pos.items():
            d = math.hypot(x - vx, y - vy)
            if d < best_d:
                best, best_d = v, d
        if best is None:
            return

        if not self.exercise_active:
            self._feedback("Start the exercise first.")
            return
        if self.phase == "select_vertex":
            self._select_next_vertex(best)
        elif self.phase == "select_neighbors":
            self._toggle_neighbor(best)
        elif self.phase == "review_calculations":
            self._feedback("Review the calculations, then apply the updates "
                           "or go back to adjust the neighbours.")
        elif self.phase == "complete":
            self._highlight_final_path(best)

    def _on_distance_select(self, event):
        sel = self.distance_tree.selection()
        if not sel or not self.exercise_active:
            return
        vertex = sel[0]
        if self.phase == "select_vertex" or self.phase == "complete":
            self._select_next_vertex(vertex)
        elif self.phase == "select_neighbors":
            self._toggle_neighbor(vertex)
        elif self.phase == "review_calculations":
            self._feedback("Review the calculations, then apply the updates "
                           "or go back to adjust the neighbours.")

    def _on_final_select(self, event):
        sel = self.final_tree.selection()
        if sel:
            self._highlight_final_path(sel[0])

    def _on_figure_change(self, event=None):
        name = self.figure_var.get()
        mod = FIGURES[name]

        self.start_box["values"] = ["A"]
        self.start_var.set("A")

        self._init_manual_state()
        self.selected_dest = None
        self.path_nodes = []
        self.path_edges = set()
        self._refresh_all()

        if self.matrix_window is not None and \
                self.matrix_window.winfo_exists():
            self.matrix_window.title(f"Adjacency Matrix — {name}")
            self._refresh_matrix()

        self._set_status(
            f"{name} loaded — {len(mod.vertices)} vertices, "
            f"{len(mod.edges)} edges. Start the exercise to begin.")

    # ------------------------------------------------------- refresh UI

    def _refresh_all(self):
        self._refresh_distance_table()
        self._refresh_exercise_panel()
        self._populate_history()
        self._populate_final_results()
        self.undo_button.configure(
            state=tk.NORMAL if self.undo_stack else tk.DISABLED)
        self.draw_graph()

    def _refresh_distance_table(self):
        self.distance_tree.delete(*self.distance_tree.get_children())
        mod = self.current_module()
        for vertex in mod.vertices:
            if not self.exercise_active or self.distances is None:
                self.distance_tree.insert("", "end", iid=vertex,
                                          values=(vertex, "—", "Ready"),
                                          tags=("ready",))
                continue

            distance = self.distances.get(vertex, math.inf)
            distance_text = self._distance_text(distance)
            if vertex in self.visited:
                status = "Visited"
                tag = "visited"
            elif self._is_inf(distance):
                status = "Unreached"
                tag = "unreached"
            else:
                status = "Reached"
                tag = "reached"
            self.distance_tree.insert("", "end", iid=vertex,
                                      values=(vertex, distance_text, status),
                                      tags=(tag,))

    def _refresh_exercise_panel(self):
        self.neighbor_area.pack_forget()
        self.calc_area.pack_forget()

        if not self.exercise_active:
            self.phase_label.config(text="Ready")
            self.current_label.config(text="")
            self.instruction_label.config(
                text="Choose a figure, click Start Exercise, then select vertex A.")
            self.feedback_var.set("")
            return

        if self.phase == "select_vertex":
            self.phase_label.config(text="Select Next Vertex")
            self.current_label.config(text="")
            self.instruction_label.config(
                text="Choose the unvisited vertex with the smallest tentative "
                     "distance from the distance table.")
        elif self.phase == "select_neighbors":
            current = self.current_vertex
            distance = self._distance_text(self.distances[current])
            self.phase_label.config(text="Examine Neighbours")
            self.current_label.config(
                text=f"Current Vertex: {current}  •  Distance: {distance}")
            self.instruction_label.config(
                text="Select the neighbours you want to examine, or use "
                     "Select All Neighbours. Then review the calculations.")
            self._populate_neighbor_buttons()
            self.neighbor_area.pack(fill="x", padx=12, pady=(0, 10))
        elif self.phase == "review_calculations":
            current = self.current_vertex
            distance = self._distance_text(self.distances[current])
            self.phase_label.config(text="Review Calculations")
            self.current_label.config(
                text=f"Current Vertex: {current}  •  Distance: {distance}")
            self.instruction_label.config(
                text="Check each calculation. Apply updates only when the "
                     "candidate distance is smaller than the existing distance.")
            self.calc_area.pack(fill="x", padx=12, pady=(0, 10))
        elif self.phase == "complete":
            self.phase_label.config(text="Exercise Complete")
            self.current_label.config(text="")
            self.instruction_label.config(
                text="Review the Final Results tab, or click a vertex to "
                     "highlight its shortest path.")

    def _populate_history(self):
        self.history_text.config(state=tk.NORMAL)
        self.history_text.delete("1.0", tk.END)
        if not self.history:
            self.history_text.insert(tk.END, "No steps recorded yet.")
        else:
            for index, entry in enumerate(self.history, start=1):
                self.history_text.insert(tk.END, f"{index}. {entry}\n")
        self.history_text.config(state=tk.DISABLED)

    # ------------------------------------------------------- adjacency matrix

    def show_matrix(self):
        if self.matrix_window is not None and \
                self.matrix_window.winfo_exists():
            self.matrix_window.lift()
            self._refresh_matrix()
            return

        win = tk.Toplevel(self.root)
        win.title(f"Adjacency Matrix — {self.figure_var.get()}")
        win.configure(bg=PANEL)
        win.geometry("560x480")
        self.matrix_window = win

        tk.Label(win, text="Adjacency Matrix", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=16,
                                                   pady=(14, 2))
        tk.Label(win, text="0 = no edge  •  weights shown for direct edges",
                 bg=PANEL, fg=SUBTLE, font=("Segoe UI", 9)).pack(anchor="w",
                                                               padx=16)
        self.matrix_frame = tk.Frame(win, bg=PANEL)
        self.matrix_frame.pack(padx=16, pady=14)
        self._refresh_matrix()

    def _refresh_matrix(self):
        if not hasattr(self, "matrix_frame") or self.matrix_frame is None \
                or not self.matrix_frame.winfo_exists():
            return
        for child in self.matrix_frame.winfo_children():
            child.destroy()

        mod = self.current_module()
        verts = list(mod.vertices)
        idx = {v: i for i, v in enumerate(verts)}
        start = self.start_var.get()

        head_bg = "#e9edf3"
        sel_bg = "#dbe7ff"
        cell_bg = "white"

        # Corner cell
        tk.Label(self.matrix_frame, text="", bg=PANEL, width=3,
                 height=1).grid(row=0, column=0)

        # Column headings
        for j, v in enumerate(verts):
            bg = sel_bg if v == start else head_bg
            tk.Label(self.matrix_frame, text=v, bg=bg, fg=TEXT,
                     font=("Consolas", 10, "bold"), width=4,
                     height=1).grid(row=0, column=j + 1, padx=1, pady=1)

        # Rows
        for i, rv in enumerate(verts):
            row_bg = sel_bg if rv == start else head_bg
            tk.Label(self.matrix_frame, text=rv, bg=row_bg, fg=TEXT,
                     font=("Consolas", 10, "bold"), width=3,
                     anchor="e").grid(row=i + 1, column=0, padx=(0, 6),
                                      pady=1)
            for j, cv in enumerate(verts):
                val = mod.matrix[idx[rv]][idx[cv]]
                if math.isinf(val):
                    text = "-"
                else:
                    text = str(int(val)) if float(val).is_integer() else str(val)
                bg = sel_bg if (rv == start or cv == start) else cell_bg
                tk.Label(self.matrix_frame, text=text, bg=bg, fg=TEXT,
                         font=("Consolas", 10), width=4,
                         height=1).grid(row=i + 1, column=j + 1, padx=1,
                                        pady=1)


def main():
    root = tk.Tk()
    DijkstraApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
