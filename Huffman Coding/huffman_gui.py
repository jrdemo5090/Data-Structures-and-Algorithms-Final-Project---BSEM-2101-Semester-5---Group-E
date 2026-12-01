import heapq
import tkinter as tk
from tkinter import ttk, messagebox


DEFAULT_FREQUENCIES = {
    "a": 2,
    "b": 4,
    "c": 8,
    "d": 16,
    "e": 16,
}

BG_COLOR = "#f4f6f8"
PANEL_COLOR = "#ffffff"
PRIMARY_COLOR = "#2563eb"
SECONDARY_COLOR = "#0d9488"
ACCENT_COLOR = PRIMARY_COLOR
TEXT_COLOR = "#1f2937"
MUTED_COLOR = "#6b7280"
LEAF_COLOR = "#e8f0fe"
NODE_COLOR = "#ffffff"
EDGE_COLOR = "#9ca3af"

BTN_BUILD = "#2563eb"
BTN_CODES = "#0d9488"
BTN_CALC = "#7c3aed"
BTN_RESET = "#64748b"
BTN_EXIT = "#dc2626"
BTN_PREV = "#d97706"
BTN_NEXT = "#16a34a"
BTN_SHOW = "#ea580c"


def flat_button(parent, text, command, bg, fg="white", pady=6):
    return tk.Button(
        parent, text=text, command=command, bg=bg, fg=fg,
        activebackground=bg, activeforeground=fg, relief="flat", bd=0,
        padx=10, pady=pady, font=("Segoe UI", 9), cursor="hand2",
    )


class Node:
    def __init__(self, char, freq, serial):
        self.char = char
        self.freq = freq
        self.serial = serial
        self.left = None
        self.right = None


class HuffmanEngine:
    def __init__(self, frequencies):
        self.frequencies = dict(frequencies)
        self.steps = []
        self.snapshots = []
        self.root = None
        self.codes = {}
        self._build()

    def _build(self):
        heap = []
        forest = []
        serial = 0
        for char, freq in self.frequencies.items():
            node = Node(char, freq, serial)
            heapq.heappush(heap, (freq, serial, node))
            forest.append(node)
            serial += 1
        self.snapshots.append(list(forest))

        while len(heap) > 1:
            freq1, _, left = heapq.heappop(heap)
            freq2, _, right = heapq.heappop(heap)
            merged = Node(None, freq1 + freq2, serial)
            merged.left = left
            merged.right = right
            heapq.heappush(heap, (merged.freq, serial, merged))
            serial += 1

            forest.remove(left)
            forest.remove(right)
            forest.append(merged)

            left_desc = self._describe(left)
            right_desc = self._describe(right)
            self.steps.append(
                "Step %d: Merged %s (freq %d) and %s (freq %d) -> new node (freq %d)"
                % (len(self.steps) + 1, left_desc, freq1, right_desc, freq2, merged.freq)
            )
            self.snapshots.append(list(forest))

        self.root = forest[0] if forest else None

    @staticmethod
    def _describe(node):
        return "'%s'" % node.char if node.char is not None else "node(%d)" % node.freq

    def generate_codes(self):
        self.codes = {}
        if self.root is None:
            return self.codes
        if self.root.left is None and self.root.right is None:
            self.codes[self.root.char] = "0"
            return self.codes
        self._traverse(self.root, "", self.codes)
        return self.codes

    @staticmethod
    def _traverse(node, code, codes):
        if node is None:
            return
        if node.char is not None:
            codes[node.char] = code if code else "0"
            return
        HuffmanEngine._traverse(node.left, code + "0", codes)
        HuffmanEngine._traverse(node.right, code + "1", codes)

    def encoded_length(self):
        self.generate_codes()
        total = 0
        rows = []
        for char, freq in self.frequencies.items():
            code = self.codes.get(char, "")
            bits = freq * len(code)
            total += bits
            rows.append((char, freq, code, len(code), bits))
        return total, rows


class FrequencyPanel(ttk.Frame):
    def __init__(self, parent, frequencies):
        super().__init__(parent)
        self.rows = []
        self._build(frequencies)

    def _build(self, frequencies):
        ttk.Label(self, text="Character Frequencies", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        ttk.Label(
            self, text="Edit values, then press Start Exercise.", foreground=MUTED_COLOR
        ).pack(anchor="w", pady=(0, 6))

        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text="Char", width=6, anchor="center").pack(side="left")
        ttk.Label(header, text="Frequency", width=10, anchor="center").pack(side="left", padx=(4, 0))
        ttk.Label(header, text="", width=4).pack(side="left")

        self.rows_frame = ttk.Frame(self)
        self.rows_frame.pack(fill="x", pady=(2, 6))

        for char, freq in frequencies.items():
            self.add_row(char, freq)

        btn_row = ttk.Frame(self)
        btn_row.pack(fill="x")
        flat_button(btn_row, "+ Add", lambda: self.add_row("", 1), SECONDARY_COLOR).pack(side="left")
        flat_button(btn_row, "- Remove", self.remove_last_row, BTN_RESET, pady=4).pack(
            side="left", padx=(6, 0)
        )

    def add_row(self, char, freq):
        row = ttk.Frame(self.rows_frame)
        row.pack(fill="x", pady=1)
        char_var = tk.StringVar(value=char)
        freq_var = tk.StringVar(value=str(freq))
        entry_style = dict(
            font=("Segoe UI", 9), relief="solid", bd=1,
            highlightthickness=0, bg="white",
        )
        tk.Entry(row, textvariable=char_var, width=4, justify="center",
                 **entry_style).pack(side="left")
        tk.Entry(row, textvariable=freq_var, width=8, justify="center",
                 **entry_style).pack(side="left", padx=(6, 0))
        flat_button(row, "x", lambda r=row: self._delete_row(r), "#fecaca",
                    fg="#991b1b", pady=2).pack(side="left", padx=(6, 0))
        self.rows.append((char_var, freq_var, row))

    def _delete_row(self, row):
        for item in self.rows:
            if item[2] is row:
                self.rows.remove(item)
                row.destroy()
                return

    def remove_last_row(self):
        if self.rows:
            _, _, row = self.rows.pop()
            row.destroy()

    def read_frequencies(self):
        frequencies = {}
        for char_var, freq_var, _ in self.rows:
            char = char_var.get().strip()
            raw = freq_var.get().strip()
            if not char and not raw:
                continue
            if not char:
                raise ValueError("Every row needs a character.")
            if char in frequencies:
                raise ValueError("Duplicate character '%s'." % char)
            try:
                freq = int(raw)
            except ValueError:
                raise ValueError("Frequency for '%s' must be a whole number." % char)
            if freq < 1:
                raise ValueError("Frequency for '%s' must be at least 1." % char)
            frequencies[char] = freq
        if len(frequencies) < 2:
            raise ValueError("At least two characters are required.")
        return frequencies

    def reset(self, frequencies):
        for _, _, row in self.rows:
            row.destroy()
        self.rows.clear()
        for char, freq in frequencies.items():
            self.add_row(char, freq)


class TreeCanvas(ttk.Frame):
    NODE_RADIUS = 26
    LEVEL_HEIGHT = 95
    LEAF_SPACING = 95

    def __init__(self, parent):
        super().__init__(parent)
        self.canvas = tk.Canvas(
            self, bg="white", highlightthickness=1, highlightbackground="#d1d5db"
        )
        vbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        hbar = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        vbar.grid(row=0, column=1, sticky="ns")
        hbar.grid(row=1, column=0, sticky="ew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    def draw_forest(self, roots, step_text, step_label, highlight_char=None):
        self.canvas.delete("all")
        self._positions = {}
        self._roots = list(roots) if roots else []
        if roots:
            positions, width, height = self._layout(roots)
            self._positions = positions
            self.canvas.configure(scrollregion=(0, 0, width, height))
            for root in roots:
                self._draw_subtree(root, positions)
            if highlight_char is not None:
                self._highlight_char_path(highlight_char)
        step_label.configure(text=step_text)

    def _layout(self, roots):
        leaves = []
        depths = {}

        def collect(node, depth):
            depths[id(node)] = depth
            if node.left is None and node.right is None:
                leaves.append(node)
            else:
                collect(node.left, depth + 1)
                collect(node.right, depth + 1)

        for root in roots:
            collect(root, 0)

        x_of = {}
        for i, leaf in enumerate(leaves):
            x_of[id(leaf)] = 70 + i * self.LEAF_SPACING

        def assign_x(node):
            if node.left is None and node.right is None:
                return x_of[id(node)]
            lx = assign_x(node.left)
            rx = assign_x(node.right)
            x = (lx + rx) / 2
            x_of[id(node)] = x
            return x

        max_depth = 0
        for root in roots:
            assign_x(root)
            max_depth = max(max_depth, self._depth(root))

        positions = {}
        for node_id, x in x_of.items():
            positions[node_id] = (x, 60 + depths[node_id] * self.LEVEL_HEIGHT)

        width = (max(x_of.values()) + 80) if x_of else 400
        height = max_depth * self.LEVEL_HEIGHT + 140
        return positions, width, height

    @staticmethod
    def _depth(node):
        if node.left is None and node.right is None:
            return 0
        return 1 + max(TreeCanvas._depth(node.left), TreeCanvas._depth(node.right))

    def _draw_subtree(self, node, positions):
        x, y = positions[id(node)]
        is_leaf = node.left is None and node.right is None

        for child, bit in ((node.left, "0"), (node.right, "1")):
            if child is None:
                continue
            cx, cy = positions[id(child)]
            self.canvas.create_line(
                x, y + self.NODE_RADIUS, cx, cy - self.NODE_RADIUS,
                fill=EDGE_COLOR, width=2,
            )
            mx, my = (x + cx) / 2, (y + cy) / 2
            self.canvas.create_text(
                mx, my - 10, text=bit, fill=MUTED_COLOR,
                font=("Segoe UI", 9, "bold"),
            )
            self._draw_subtree(child, positions)

        fill = LEAF_COLOR if is_leaf else NODE_COLOR
        outline = ACCENT_COLOR if is_leaf else "#d1d5db"
        self.canvas.create_oval(
            x - self.NODE_RADIUS, y - self.NODE_RADIUS,
            x + self.NODE_RADIUS, y + self.NODE_RADIUS,
            fill=fill, outline=outline, width=2,
        )
        self.canvas.create_text(
            x, y - (6 if is_leaf else 0), text=str(node.freq),
            fill=TEXT_COLOR, font=("Segoe UI", 10, "bold"),
        )
        if is_leaf:
            self.canvas.create_text(
                x, y + 12, text=str(node.char),
                fill=ACCENT_COLOR, font=("Segoe UI", 9, "bold"),
            )

    @staticmethod
    def _find_char_path(node, char):
        if node is None:
            return None
        if node.char == char:
            return [node]
        for child in (node.left, node.right):
            path = TreeCanvas._find_char_path(child, char)
            if path is not None:
                return [node] + path
        return None

    def _highlight_char_path(self, char):
        for root in self._roots:
            path = self._find_char_path(root, char)
            if not path:
                continue
            for node in path:
                x, y = self._positions[id(node)]
                self.canvas.create_oval(
                    x - self.NODE_RADIUS - 5, y - self.NODE_RADIUS - 5,
                    x + self.NODE_RADIUS + 5, y + self.NODE_RADIUS + 5,
                    outline="#dc2626", width=3,
                )
            for parent, child in zip(path, path[1:]):
                px, py = self._positions[id(parent)]
                cx, cy = self._positions[id(child)]
                self.canvas.create_line(
                    px, py + self.NODE_RADIUS, cx, cy - self.NODE_RADIUS,
                    fill="#dc2626", width=5,
                )
                bit = "0" if parent.left is child else "1"
                mx, my = (px + cx) / 2, (py + cy) / 2
                self.canvas.create_text(
                    mx, my - 10, text=bit, fill="#dc2626",
                    font=("Segoe UI", 9, "bold"),
                )
            break


class HuffmanGUI(tk.Toplevel):
    def __init__(self, on_back=None, parent=None):
        if parent is None:
            # Standalone mode: create a hidden root so this window still works.
            parent = tk.Tk()
            parent.withdraw()
            self._hidden_root = parent
        else:
            self._hidden_root = None
        super().__init__(parent)
        self.on_back = on_back
        self.title("Huffman Coding Visualizer")
        self.geometry("1150x780")
        self.minsize(900, 640)
        self.configure(bg=BG_COLOR)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.engine = None
        self.answer_engine = None
        self.manual_forest = []
        self.manual_steps = []
        self.selected_nodes = []
        self.forest_buttons = {}
        self.code_entries = {}
        self.exercise_active = False
        self.exercise_complete = False
        self.next_serial = 0
        self.step_index = 0

        self._build_header()
        self._build_body()
        self._build_status()

    def _build_header(self):
        header = tk.Frame(self, bg=ACCENT_COLOR, pady=14)
        header.pack(fill="x")
        tk.Label(
            header, text="Huffman Coding Visualizer",
            font=("Segoe UI", 18, "bold"), bg=ACCENT_COLOR, fg="white",
        ).pack()
        tk.Label(
            header, text="Interactive Data Compression Algorithm",
            font=("Segoe UI", 10), bg=ACCENT_COLOR, fg="#dbeafe",
        ).pack()

    def _build_body(self):
        body = tk.Frame(self, bg=BG_COLOR)
        body.pack(fill="both", expand=True, padx=14, pady=12)

        left = tk.Frame(body, bg=PANEL_COLOR, highlightthickness=1,
                        highlightbackground="#e5e7eb")
        left.pack(side="left", fill="y", padx=(0, 12))

        middle = tk.Frame(body, bg=PANEL_COLOR, highlightthickness=1,
                          highlightbackground="#e5e7eb")
        middle.pack(side="left", fill="both", expand=True, padx=(0, 12))

        right = tk.Frame(body, bg=PANEL_COLOR, highlightthickness=1,
                         highlightbackground="#e5e7eb", width=320)
        right.pack_propagate(False)
        right.pack(side="left", fill="y")

        self.freq_panel = FrequencyPanel(left, DEFAULT_FREQUENCIES)
        self.freq_panel.pack(fill="x", padx=14, pady=(14, 8))

        self._build_controls(left)
        self._build_step_controls(left)

        self._build_tree_area(middle)

        self._build_codes_table(right)
        self._build_results_table(right)

    def _section_title(self, parent, text):
        ttk.Label(parent, text=text, font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(10, 4)
        )

    def _build_controls(self, parent):
        self._section_title(parent, "Controls")
        grid = ttk.Frame(parent)
        grid.pack(fill="x", padx=14)
        buttons = [
            ("Start Exercise", self.start_exercise, BTN_BUILD),
            ("Calculate Encoded Length", self.calculate_length, BTN_CALC),
            ("Reset", self.reset_all, BTN_RESET),
            ("Exit", self._on_close, BTN_EXIT),
        ]
        if self.on_back is not None:
            buttons.insert(len(buttons) - 1, ("Back", self._go_back, "#475569"))
        for i, (label, cmd, color) in enumerate(buttons):
            flat_button(grid, label, cmd, color).grid(
                row=i // 2, column=i % 2, sticky="ew", padx=2, pady=3
            )
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

    def _build_step_controls(self, parent):
        self._section_title(parent, "Manual Merge")
        row = ttk.Frame(parent)
        row.pack(fill="x", padx=14, pady=(0, 6))
        self.merge_btn = flat_button(
            row, "Merge Selected", self._merge_selected, BTN_NEXT
        )
        self.merge_btn.pack(side="left", expand=True, fill="x", padx=(0, 3))
        self.clear_btn = flat_button(
            row, "Clear Selection", self._clear_selection, BTN_RESET
        )
        self.clear_btn.pack(side="left", expand=True, fill="x", padx=(3, 0))
        self.step_label = tk.Label(
            parent, text="Start the exercise to begin.", bg=PANEL_COLOR,
            fg=MUTED_COLOR, font=("Segoe UI", 9), wraplength=300,
            justify="left",
        )
        self.step_label.pack(fill="x", padx=14, pady=(2, 8))

        self._section_title(parent, "Current Forest")
        self.forest_frame = tk.Frame(parent, bg=PANEL_COLOR)
        self.forest_frame.pack(fill="x", padx=14, pady=(0, 10))
        self._update_manual_buttons()

    def _build_codes_table(self, parent):
        self._section_title(parent, "Enter Huffman Codes")
        self.code_status_var = tk.StringVar(value="Complete the tree to enter codes.")
        tk.Label(
            parent, textvariable=self.code_status_var, bg=PANEL_COLOR,
            fg=MUTED_COLOR, font=("Segoe UI", 9), wraplength=292,
            justify="left",
        ).pack(fill="x", padx=14, pady=(0, 6))
        self.code_rows_frame = tk.Frame(parent, bg=PANEL_COLOR)
        self.code_rows_frame.pack(fill="x", padx=14, pady=(0, 10))
        self._clear_code_entries()

    def _build_results_table(self, parent):
        container = tk.Frame(parent, bg=PANEL_COLOR)
        container.pack(fill="x", padx=14, pady=(0, 14))
        self._section_title(container, "Compression Results")
        frame = ttk.Frame(container)
        frame.pack(fill="x")
        cols = ("char", "freq", "bits", "len", "total")
        self.results_tree = ttk.Treeview(frame, columns=cols, show="headings", height=5)
        for col, text, w in [("char", "Char", 45), ("freq", "Freq", 50),
                             ("bits", "Binary", 80), ("len", "Len", 40),
                             ("total", "Bits", 50)]:
            self.results_tree.heading(col, text=text)
            self.results_tree.column(col, width=w, anchor="center")
        self.results_tree.pack(fill="x")

    def _build_tree_footer(self, parent):
        footer = tk.Frame(
            parent, bg="#eff6ff", highlightthickness=1,
            highlightbackground=ACCENT_COLOR,
        )
        footer.pack(fill="x", side="bottom", padx=14, pady=(0, 14))
        self.tree_footer_label = tk.Label(
            footer, text="Total encoded length: -", bg="#eff6ff",
            font=("Segoe UI", 11, "bold"), fg=ACCENT_COLOR, pady=10,
        )
        self.tree_footer_label.pack(fill="x")

    def _build_tree_area(self, parent):
        tk.Label(
            parent, text="Huffman Tree", font=("Segoe UI", 12, "bold"),
            bg=PANEL_COLOR, fg=TEXT_COLOR,
        ).pack(anchor="w", padx=14, pady=(14, 6))
        self._build_tree_footer(parent)
        self.tree_canvas = TreeCanvas(parent)
        self.tree_canvas.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _build_status(self):
        self.status_var = tk.StringVar(value="Ready. Enter frequencies and start the exercise.")
        tk.Label(
            self, textvariable=self.status_var, bg="#e5e7eb", fg=MUTED_COLOR,
            font=("Segoe UI", 9), anchor="w", padx=14, pady=6,
        ).pack(fill="x", side="bottom")

    def destroy(self, *args):
        super().destroy()
        if self._hidden_root is not None:
            self._hidden_root.destroy()
            self._hidden_root = None

    def _go_back(self):
        if self.on_back is not None:
            self.on_back()
        else:
            self.destroy()

    def _on_close(self):
        self._go_back()

    def _set_status(self, msg):
        self.status_var.set(msg)

    def _validate_and_build(self):
        try:
            freqs = self.freq_panel.read_frequencies()
        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc), parent=self)
            self._set_status("Invalid input: %s" % exc)
            return None
        return HuffmanEngine(freqs)

    def start_exercise(self):
        try:
            freqs = self.freq_panel.read_frequencies()
        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc), parent=self)
            self._set_status("Invalid input: %s" % exc)
            return

        self.answer_engine = HuffmanEngine(freqs)
        self.engine = None
        self.manual_forest = [
            Node(char, freq, serial)
            for serial, (char, freq) in enumerate(freqs.items())
        ]
        self.manual_steps = []
        self.selected_nodes = []
        self.next_serial = len(freqs)
        self.exercise_active = True
        self.exercise_complete = False
        self.step_index = 0
        self._clear_tables()
        self._populate_forest_buttons()
        self._draw_manual_state()
        self._update_manual_buttons()
        self._set_status(
            "Exercise started. Select the two nodes with the smallest frequencies to merge."
        )

    def _node_name(self, node):
        return "'%s'" % node.char if node.char is not None else "node#%d" % node.serial

    def _node_label(self, node):
        return "%s (%d)" % (self._node_name(node), node.freq)

    def _correct_pair(self):
        return sorted(self.manual_forest, key=lambda n: (n.freq, n.serial))[:2]

    def _clear_forest_buttons(self):
        for child in self.forest_frame.winfo_children():
            child.destroy()
        self.forest_buttons.clear()

    def _populate_forest_buttons(self):
        self._clear_forest_buttons()
        for node in self.manual_forest:
            btn = tk.Button(
                self.forest_frame, text=self._node_label(node),
                command=lambda n=node: self._select_root(n),
                font=("Segoe UI", 9), relief="flat", bd=0, padx=8, pady=5,
                cursor="hand2",
            )
            btn.pack(side="left", padx=2, pady=2)
            self.forest_buttons[node] = btn
        self._paint_forest_buttons()

    def _paint_forest_buttons(self):
        for node, btn in self.forest_buttons.items():
            selected = any(n is node for n in self.selected_nodes)
            if not self.exercise_active or self.exercise_complete:
                btn.configure(state="disabled", bg="#9ca3af", fg="white",
                              activebackground="#9ca3af")
            elif selected:
                btn.configure(state="normal", bg="#0d9488", fg="white",
                              activebackground="#0f766e")
            else:
                btn.configure(state="normal", bg="#2563eb", fg="white",
                              activebackground="#1d4ed8")

    def _select_root(self, node):
        if not self.exercise_active or self.exercise_complete:
            return
        if not any(n is node for n in self.manual_forest):
            return
        if any(n is node for n in self.selected_nodes):
            self.selected_nodes = [n for n in self.selected_nodes if n is not node]
        elif len(self.selected_nodes) < 2:
            self.selected_nodes.append(node)
        else:
            self._set_status("Select only two nodes to merge.")
            return
        self._paint_forest_buttons()
        self._update_manual_buttons()
        if len(self.selected_nodes) == 2:
            pair = " and ".join(self._node_label(n) for n in self.selected_nodes)
            self._set_status("Selected %s. Press Merge Selected to validate." % pair)
        elif self.selected_nodes:
            self._set_status("Select one more node to merge.")
        else:
            self._set_status("Selection cleared. Select the two smallest nodes to merge.")

    def _clear_selection(self):
        if not self.exercise_active or self.exercise_complete:
            return
        self.selected_nodes = []
        self._paint_forest_buttons()
        self._update_manual_buttons()
        self._set_status("Selection cleared. Select the two smallest nodes to merge.")

    def _merge_selected(self):
        if not self.exercise_active or self.exercise_complete:
            return
        if len(self.selected_nodes) != 2:
            self._set_status("Select exactly two forest nodes before merging.")
            self._update_manual_buttons()
            return

        correct = self._correct_pair()
        selected_ids = {id(n) for n in self.selected_nodes}
        correct_ids = {id(n) for n in correct}
        if selected_ids != correct_ids:
            pair = " and ".join(self._node_label(n) for n in correct)
            self.selected_nodes = []
            self._paint_forest_buttons()
            self._update_manual_buttons()
            self._set_status(
                "Wrong pair. The two smallest nodes are %s. Try again." % pair
            )
            return

        left, right = correct
        merged = Node(None, left.freq + right.freq, self.next_serial)
        merged.left = left
        merged.right = right
        self.next_serial += 1
        self.manual_forest = [
            n for n in self.manual_forest if n is not left and n is not right
        ]
        self.manual_forest.append(merged)

        step_text = (
            "Step %d: Merged %s (freq %d) and %s (freq %d) -> new node (freq %d)"
            % (
                len(self.manual_steps) + 1,
                self._node_name(left), left.freq,
                self._node_name(right), right.freq,
                merged.freq,
            )
        )
        self.manual_steps.append(step_text)
        self.selected_nodes = []

        if len(self.manual_forest) == 1:
            self._finish_exercise()
            return

        self._populate_forest_buttons()
        self._draw_manual_state(step_text)
        self._update_manual_buttons()
        self._set_status(
            "Merged. %d trees remain. Select the next two smallest nodes."
            % len(self.manual_forest)
        )

    def _finish_exercise(self):
        self.exercise_active = False
        self.exercise_complete = True
        self.engine = self.answer_engine
        self.selected_nodes = []
        self._populate_forest_buttons()
        self.tree_canvas.draw_forest(
            self.manual_forest, "Complete Huffman tree built.", self.step_label
        )
        self._populate_code_entries()
        self._update_manual_buttons()
        self._set_status(
            "Exercise complete! Enter each Huffman code, then Calculate Encoded Length."
        )

    def _draw_manual_state(self, step_text=None):
        if not self.manual_forest:
            self.tree_canvas.canvas.delete("all")
            self.step_label.configure(text="Start the exercise to begin.")
            return
        if step_text is None:
            step_text = (
                self.manual_steps[-1]
                if self.manual_steps
                else "Initial state: %d leaf nodes in the forest." % len(self.manual_forest)
            )
        self.tree_canvas.draw_forest(self.manual_forest, step_text, self.step_label)

    def _update_manual_buttons(self):
        active = self.exercise_active and not self.exercise_complete
        self.merge_btn.configure(state="normal" if active else "disabled")
        self.clear_btn.configure(
            state="normal" if active and self.selected_nodes else "disabled"
        )
        self._paint_forest_buttons()

    def _clear_code_entries(self):
        self.code_entries = {}
        for child in self.code_rows_frame.winfo_children():
            child.destroy()
        self.code_status_var.set("Complete the tree to enter codes.")

    def _populate_code_entries(self):
        self._clear_code_entries()
        if self.engine is None:
            return
        header = tk.Frame(self.code_rows_frame, bg=PANEL_COLOR)
        header.pack(fill="x", pady=(0, 4))
        for text, width in (("Char", 3), ("Freq", 4), ("Code", 7)):
            tk.Label(
                header, text=text, bg=PANEL_COLOR, fg=MUTED_COLOR,
                font=("Segoe UI", 8, "bold"), width=width, anchor="center",
            ).pack(side="left", padx=1)
        for char, freq in self.engine.frequencies.items():
            row = tk.Frame(self.code_rows_frame, bg=PANEL_COLOR)
            row.pack(fill="x", pady=1)
            tk.Label(
                row, text=char, bg=PANEL_COLOR, fg=TEXT_COLOR,
                font=("Segoe UI", 9, "bold"), width=3, anchor="center",
            ).pack(side="left", padx=1)
            tk.Label(
                row, text=str(freq), bg=PANEL_COLOR, fg=TEXT_COLOR,
                font=("Segoe UI", 9), width=4, anchor="center",
            ).pack(side="left", padx=1)
            entry = tk.Entry(
                row, width=7, justify="center", font=("Segoe UI", 9),
                relief="solid", bd=1, highlightthickness=0, bg="white",
                fg=TEXT_COLOR, insertbackground=TEXT_COLOR,
            )
            entry.pack(side="left", padx=1)
            self.code_entries[char] = entry
        self.code_status_var.set(
            "Enter the binary code for each character, then Calculate Encoded Length."
        )

    def _style_code_entries(self, correct_codes, wrong_chars):
        for char, entry in self.code_entries.items():
            code = entry.get().strip()
            if char in wrong_chars or code != correct_codes.get(char):
                entry.configure(bg="#fee2e2", fg="#991b1b",
                                insertbackground="#991b1b")
            else:
                entry.configure(bg="#dcfce7", fg="#166534",
                                insertbackground="#166534")

    def _clear_tables(self):
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        self.tree_footer_label.configure(text="Total encoded length: -")
        self._clear_code_entries()

    def calculate_length(self):
        if self.engine is None or not self.exercise_complete:
            messagebox.showinfo("Not Complete", "Complete the Huffman exercise first.", parent=self)
            return

        correct_codes = self.engine.generate_codes()
        user_codes = {}
        wrong_chars = []
        for char in self.engine.frequencies:
            entry = self.code_entries.get(char)
            code = entry.get().strip() if entry is not None else ""
            user_codes[char] = code
            if code != correct_codes.get(char):
                wrong_chars.append(char)

        wrong_set = set(wrong_chars)
        self._style_code_entries(correct_codes, wrong_set)

        if wrong_chars:
            first = wrong_chars[0]
            correct = correct_codes.get(first, "-")
            self.tree_canvas.draw_forest(
                self.manual_forest,
                "Incorrect code for '%s'. Correct code is %s."
                % (first, correct),
                self.step_label,
                highlight_char=first,
            )
            details = ", ".join("'%s'" % char for char in wrong_chars)
            self.code_status_var.set(
                "Incorrect codes entered for: %s. Follow the highlighted path."
                % details
            )
            self._set_status(
                "Some codes are incorrect. The correct path is highlighted."
            )
            return

        total = 0
        rows = []
        for char, freq in self.engine.frequencies.items():
            code = user_codes[char]
            bits = freq * len(code)
            total += bits
            rows.append((char, freq, code, len(code), bits))

        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        for char, freq, code, length, bits in rows:
            self.results_tree.insert("", "end", values=(char, freq, code, length, bits))
        self.tree_footer_label.configure(text="Total encoded length: %d bits" % total)
        self.tree_canvas.draw_forest(
            self.manual_forest,
            "All codes correct. Encoded length: %d bits." % total,
            self.step_label,
        )
        self.code_status_var.set("All codes correct. Encoded length calculated.")
        self._set_status("Encoded length calculated: %d bits." % total)

    def reset_all(self):
        self.engine = None
        self.answer_engine = None
        self.manual_forest = []
        self.manual_steps = []
        self.selected_nodes = []
        self.next_serial = 0
        self.exercise_active = False
        self.exercise_complete = False
        self.step_index = 0
        self.freq_panel.reset(DEFAULT_FREQUENCIES)
        self.tree_canvas.canvas.delete("all")
        self._clear_forest_buttons()
        self._clear_tables()
        self.step_label.configure(text="Start the exercise to begin.")
        self._update_manual_buttons()
        self._set_status("Ready. Enter frequencies and start the exercise.")


def main():
    app = HuffmanGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
