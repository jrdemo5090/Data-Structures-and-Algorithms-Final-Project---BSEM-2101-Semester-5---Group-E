import importlib.util
import os
import sys
import tkinter as tk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BACKGROUND = "#F0F4F8"
NAVY = "#172554"
TEXT_COLOR = "#334155"
MUTED_COLOR = "#64748B"
CARD_BORDER = "#D7DEE8"
WHITE = "#FFFFFF"

ACCENTS = {
    "hanoi": "#16A34A",
    "dijkstra": "#2563EB",
    "huffman": "#7C3AED",
    "binary": "#EA580C",
}


# ---------------------------------------------------------------------------
# Card icons (small canvases drawn in code)
# ---------------------------------------------------------------------------

def _draw_hanoi_icon(canvas):
    # Three rods with stacked disks.
    canvas.create_line(18, 58, 62, 58, fill="#475569", width=4)
    for x in (26, 42, 58):
        canvas.create_line(x, 10, x, 56, fill="#94A3B8", width=3)
    for i, w in enumerate((34, 26, 18)):
        canvas.create_rectangle(
            42 - w / 2, 50 - i * 10, 42 + w / 2, 58 - i * 10,
            fill=ACCENTS["hanoi"], outline="", width=0,
        )


def _draw_dijkstra_icon(canvas):
    # Small weighted graph: nodes and connecting edges.
    pts = [(18, 14), (50, 10), (66, 34), (30, 40), (46, 56)]
    for a, b in ((0, 1), (1, 2), (0, 3), (3, 1), (3, 4), (2, 4)):
        canvas.create_line(*pts[a], *pts[b], fill="#94A3B8", width=2)
    for x, y in pts:
        canvas.create_oval(x - 6, y - 6, x + 6, y + 6,
                           fill=ACCENTS["dijkstra"], outline="")
        canvas.create_text(x, y, text="", fill="white")


def _draw_huffman_icon(canvas):
    # Binary tree: root, two children, two leaves.
    canvas.create_line(40, 8, 24, 26, fill="#94A3B8", width=2)
    canvas.create_line(40, 8, 56, 26, fill="#94A3B8", width=2)
    canvas.create_line(24, 26, 16, 48, fill="#94A3B8", width=2)
    canvas.create_line(24, 26, 32, 48, fill="#94A3B8", width=2)
    canvas.create_line(56, 26, 50, 48, fill="#94A3B8", width=2)
    canvas.create_line(56, 26, 64, 48, fill="#94A3B8", width=2)
    nodes = [(40, 8, ACCENTS["huffman"]), (24, 26, "#A78BFA"),
             (56, 26, "#A78BFA"), (16, 48, "#DDD6FE"), (32, 48, "#DDD6FE"),
             (50, 48, "#DDD6FE"), (64, 48, "#DDD6FE")]
    for x, y, color in nodes:
        canvas.create_oval(x - 6, y - 6, x + 6, y + 6,
                           fill=color, outline="")


def _draw_binary_icon(canvas):
    # Perfect binary tree of 7 nodes.
    canvas.create_line(40, 10, 22, 30, fill="#94A3B8", width=2)
    canvas.create_line(40, 10, 58, 30, fill="#94A3B8", width=2)
    canvas.create_line(22, 30, 10, 50, fill="#94A3B8", width=2)
    canvas.create_line(22, 30, 34, 50, fill="#94A3B8", width=2)
    canvas.create_line(58, 30, 46, 50, fill="#94A3B8", width=2)
    canvas.create_line(58, 30, 70, 50, fill="#94A3B8", width=2)
    nodes = [(40, 10, ACCENTS["binary"]), (22, 30, "#FB923C"),
             (58, 30, "#FB923C"), (10, 50, "#FED7AA"), (34, 50, "#FED7AA"),
             (46, 50, "#FED7AA"), (70, 50, "#FED7AA")]
    for x, y, color in nodes:
        canvas.create_oval(x - 6, y - 6, x + 6, y + 6,
                           fill=color, outline="")


ICON_DRAWERS = {
    "hanoi": _draw_hanoi_icon,
    "dijkstra": _draw_dijkstra_icon,
    "huffman": _draw_huffman_icon,
    "binary": _draw_binary_icon,
}


# ---------------------------------------------------------------------------
# Module loading (folders contain spaces, so load by path)
# ---------------------------------------------------------------------------

def _load_module(path, name):
    # Problem folders import their own sibling modules (e.g. hanoi_logic),
    # so put the module's directory on sys.path while it loads.
    module_dir = os.path.dirname(os.path.abspath(path))
    added = module_dir not in sys.path
    if added:
        sys.path.insert(0, module_dir)
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        if added:
            sys.path.remove(module_dir)


def _load_gui(key):
    """Import the GUI module for a problem. Cached per key."""
    if key not in _gui_modules:
        _gui_modules[key] = _GUI_PATHS[key]()
    return _gui_modules[key]


_gui_modules = {}


# ---------------------------------------------------------------------------
# Launchers — each returns a callable that closes the problem window
# ---------------------------------------------------------------------------

_active_window = {"widget": None, "close": None}


def _open_problem(key):
    """Hide the dashboard and open the selected problem's GUI."""
    global _gui_modules
    dashboard.withdraw()

    module = _load_gui(key)

    # All problems open as Toplevels of the dashboard so they share a single
    # Tk interpreter — separate Tk() roots render ttk widgets unreliably.
    if key == "hanoi":
        app = module.TowerOfHanoiApp(on_back=_close_problem, parent=dashboard)
        close = lambda: app.root.destroy()
    elif key == "dijkstra":
        root = tk.Toplevel(dashboard)
        module.DijkstraApp(root, on_back=_close_problem)
        close = lambda: root.destroy()
    elif key == "huffman":
        app = module.HuffmanGUI(on_back=_close_problem, parent=dashboard)
        close = lambda: app.destroy()
    elif key == "binary":
        app = module.BinaryTreeGUI(on_back=_close_problem, parent=dashboard)
        close = lambda: app.window.destroy()

    _active_window["close"] = close


def _close_problem():
    """Destroy the problem window (if any) and return to the dashboard."""
    close = _active_window["close"]
    _active_window["close"] = None
    if close is not None:
        try:
            close()
        except tk.TclError:
            pass
    dashboard.deiconify()
    dashboard.lift()


# Paths resolved lazily so import order doesn't matter.
_GUI_PATHS = {}


def _resolve_paths():
    _GUI_PATHS.update({
        "hanoi": lambda: _load_module(
            os.path.join(BASE_DIR, "Tower Of Hanoi", "tower_gui.py"), "hanoi_gui"),
        "dijkstra": lambda: _load_module(
            os.path.join(BASE_DIR, "Dijkstra Algorithm", "dijkstra_gui.py"),
            "dijkstra_gui"),
        "huffman": lambda: _load_module(
            os.path.join(BASE_DIR, "Huffman Coding", "huffman_gui.py"), "huffman_gui"),
        "binary": lambda: _load_module(
            os.path.join(BASE_DIR, "Binary Tree", "trasversal_gui.py"), "binary_gui"),
    })


# ---------------------------------------------------------------------------
# Dashboard UI
# ---------------------------------------------------------------------------

def _make_button(parent, text, command, color, hover_color):
    button = tk.Button(
        parent,
        text=text,
        command=command,
        font=("Segoe UI", 10, "bold"),
        bg=color,
        fg="white",
        activebackground=hover_color,
        activeforeground="white",
        relief="flat",
        bd=0,
        padx=14,
        pady=8,
        cursor="hand2",
    )
    button.bind("<Enter>",
                lambda e, b=button, c=hover_color: b.configure(bg=c))
    button.bind("<Leave>",
                lambda e, b=button, c=color: b.configure(bg=c))
    return button


def _build_card(parent, key, title, description):
    accent = ACCENTS[key]
    card = tk.Frame(
        parent,
        bg=WHITE,
        highlightbackground=CARD_BORDER,
        highlightthickness=1,
    )
    card.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    icon = tk.Canvas(card, width=80, height=60, bg=WHITE,
                     highlightthickness=0)
    icon.pack(pady=(16, 4))
    ICON_DRAWERS[key](icon)

    tk.Label(card, text=title, font=("Segoe UI", 13, "bold"),
             bg=WHITE, fg=NAVY).pack(pady=(2, 4))

    tk.Label(card, text=description, font=("Segoe UI", 9),
             bg=WHITE, fg=MUTED_COLOR, wraplength=300, justify="center",
             padx=14).pack(pady=(0, 12))

    _make_button(card, "Open", lambda: _open_problem(key),
                 accent, accent).pack(pady=(0, 16))


def _build_dashboard():
    global dashboard
    dashboard = tk.Tk()
    dashboard.title("Data Structures and Algorithms")
    dashboard.geometry("980x640")
    dashboard.minsize(860, 560)
    dashboard.configure(bg=BACKGROUND)

    header = tk.Frame(dashboard, bg=BACKGROUND)
    header.pack(fill=tk.X, padx=28, pady=(24, 4))

    tk.Label(header, text="DATA STRUCTURES AND ALGORITHMS",
             font=("Segoe UI", 26, "bold"), bg=BACKGROUND,
             fg=NAVY).pack(anchor="w")
    tk.Label(header,
             text="Select a problem to explore its interactive visualisation.",
             font=("Segoe UI", 11, "italic"), bg=BACKGROUND,
             fg=TEXT_COLOR).pack(anchor="w", pady=(2, 12))

    grid = tk.Frame(dashboard, bg=BACKGROUND)
    grid.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))

    problems = [
        ("hanoi", "Tower of Hanoi",
         "Recursive disk-movement simulator with animated puzzle solving."),
        ("dijkstra", "Dijkstra's Algorithm",
         "Interactive weighted-graph visualiser for shortest paths."),
        ("huffman", "Huffman Coding",
         "Step-by-step Huffman tree builder and compression calculator."),
        ("binary", "Binary Tree",
         "Animated visualiser for all four tree traversal orders."),
    ]

    for row in range(2):
        grid.grid_rowconfigure(row, weight=1)
    for col in range(2):
        grid.grid_columnconfigure(col, weight=1)

    for i, (key, title, desc) in enumerate(problems):
        card_holder = tk.Frame(grid, bg=BACKGROUND)
        card_holder.grid(row=i // 2, column=i % 2, sticky="nsew",
                         padx=10, pady=10)
        _build_card(card_holder, key, title, desc)

    tk.Label(dashboard,
             text="DCOMP320  |  Data Structures & Algorithm Analysis",
             font=("Segoe UI", 9), bg=BACKGROUND,
             fg=MUTED_COLOR).pack(side=tk.BOTTOM, pady=10)


if __name__ == "__main__":
    _resolve_paths()
    _build_dashboard()
    dashboard.mainloop()
