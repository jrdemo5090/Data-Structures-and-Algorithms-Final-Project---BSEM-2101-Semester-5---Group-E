"""
Binary Tree Traversal Visualizer
--------------------------------
A graphical version of the Binary Tree Traversal assignment.

This program recreates the same perfect binary tree containing 31 nodes
(numbered 1 to 31), visualises it on a Tkinter canvas, and lets you
practise the four standard traversals (Pre-order, In-order, Post-order
and Level-order) by clicking the nodes yourself.

Run with:  python trasversal_gui.py
"""

import tkinter as tk
from collections import deque


# ============================================================
# 1. BINARY TREE STRUCTURE
# ============================================================

# Define the structure of each binary tree node.
class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None


# Create 31 nodes and store them in a dictionary.
nodes = {}
for i in range(1, 32):
    nodes[i] = Node(i)

# Connect each parent node to its left and right children.
for i in range(1, 16):
    nodes[i].left = nodes[2 * i]       # Connect the left child.
    nodes[i].right = nodes[2 * i + 1]  # Connect the right child.

# Set node 1 as the root of the tree.
root = nodes[1]


# ============================================================
# 2. TRAVERSAL ALGORITHMS
#    Each traversal returns the ordered list of visited node
#    values instead of printing them.
# ============================================================

def preorder(node):
    """Root -> Left -> Right."""
    result = []
    if node is None:
        return result
    result.append(node.data)
    result.extend(preorder(node.left))
    result.extend(preorder(node.right))
    return result


def inorder(node):
    """Left -> Root -> Right."""
    result = []
    if node is None:
        return result
    result.extend(inorder(node.left))
    result.append(node.data)
    result.extend(inorder(node.right))
    return result


def postorder(node):
    """Left -> Right -> Root."""
    result = []
    if node is None:
        return result
    result.extend(postorder(node.left))
    result.extend(postorder(node.right))
    result.append(node.data)
    return result


def levelorder(root_node):
    """Visit nodes level by level using a deque queue."""
    result = []
    queue = deque([root_node])
    while queue:
        node = queue.popleft()
        result.append(node.data)
        if node.left:
            queue.append(node.left)
        if node.right:
            queue.append(node.right)
    return result


# ============================================================
# 3. GUI APPLICATION
# ============================================================

# ---- Visual constants -------------------------------------------------
NODE_RADIUS = 22
LEVEL_HEIGHT = 78          # Vertical distance between tree levels.
NODE_SPACING = 88          # Horizontal distance between leaf siblings.
MAX_LEVEL = 4              # Deepest level (nodes 16..31).
LEAF_COUNT = 16            # Nodes 16..31 occupy the lowest level.
TREE_WIDTH = (LEAF_COUNT - 1) * NODE_SPACING + 2 * NODE_RADIUS

# ---- Colour palette ---------------------------------------------------
BG_COLOUR = "#F4F6F8"
CARD_COLOUR = "#FFFFFF"
TITLE_COLOUR = "#1F2937"
SUBTITLE_COLOUR = "#6B7280"

# Node fill colours for the different roles.
ROOT_FILL = "#2563EB"      # Blue   - root
INTERNAL_FILL = "#0891B2"  # Teal   - internal nodes
LEAF_FILL = "#D97706"      # Amber  - leaf nodes

# Node outline colours while practising.
VISITED_FILL = "#16A34A"   # Green  - correctly picked
WRONG_FILL = "#DC2626"     # Red    - wrong pick flash
TEXT_COLOUR = "#FFFFFF"
LINE_COLOUR = "#9CA3AF"

WRONG_FLASH_DELAY = 350    # Milliseconds before a wrong node is restored.


class BinaryTreeGUI:
    """Tkinter application that visualises the binary tree."""

    def __init__(self, on_back=None, parent=None):
        self.on_back = on_back
        if parent is None:
            # Standalone mode: create a hidden root so this window still works.
            parent = tk.Tk()
            parent.withdraw()
            self._hidden_root = parent
        else:
            self._hidden_root = None
        self.window = tk.Toplevel(parent)
        self.window.title("Binary Tree Traversal Visualizer")
        self.window.configure(bg=BG_COLOUR)
        self.window.minsize(1000, 780)
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)

        # Match Tkinter's pixel scaling to the display DPI so the
        # canvas and text render sharply instead of looking blurry.
        try:
            dpi_scale = self.window.winfo_fpixels("1i") / 72.0
            self.window.tk.call("tk", "scaling", dpi_scale)
        except tk.TclError:
            pass

        # Manual traversal-practice state.
        self.practice = None          # Active traversal exercise dict.
        self.picked_order = []        # Nodes the user has picked correctly.
        self.picked_set = set()
        self.wrong_count = 0
        self.wrong_flash_after = None
        self.wrong_flash_data = None
        self.node_items = {}   # data -> dict of canvas item ids.

        self._build_layout()
        self._draw_tree()

    # ----------------------------------------------------------
    # Layout construction
    # ----------------------------------------------------------
    def _build_layout(self):
        main_frame = tk.Frame(self.window, bg=BG_COLOUR, padx=20, pady=14)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ---- Header ------------------------------------------------
        header = tk.Frame(main_frame, bg=BG_COLOUR)
        header.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            header,
            text="Binary Tree Traversal Visualizer",
            font=("Segoe UI", 18, "bold"),
            fg=TITLE_COLOUR,
            bg=BG_COLOUR,
        ).pack(anchor=tk.W)

        tk.Label(
            header,
            text="Choose a traversal, then click the nodes in the correct "
                 "order. Wrong picks are rejected so you can try again.",
            font=("Segoe UI", 10),
            fg=SUBTITLE_COLOUR,
            bg=BG_COLOUR,
            wraplength=900,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(4, 0))

        # ---- Tree canvas ------------------------------------------
        canvas_height = 6 * LEVEL_HEIGHT + 2 * NODE_RADIUS + 30
        self.canvas = tk.Canvas(
            main_frame,
            width=TREE_WIDTH + 40,
            height=canvas_height,
            bg=CARD_COLOUR,
            highlightthickness=1,
            highlightbackground="#E5E7EB",
        )
        self.canvas.pack(pady=(0, 10))

        # ---- All controls in a single row --------------------------
        controls = tk.Frame(main_frame, bg=BG_COLOUR)
        controls.pack(fill=tk.X, pady=(0, 14))

        button_style = dict(
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=16,
            pady=8,
            cursor="hand2",
        )

        self.traversal_buttons = []
        for text in ("Pre-order", "In-order", "Post-order", "Level-order"):
            btn = tk.Button(
                controls,
                text=text,
                fg="white",
                bg="#2563EB",
                activebackground="#1D4ED8",
                activeforeground="white",
                command=lambda t=text: self.start_traversal(t),
                **button_style,
            )
            btn.pack(side=tk.LEFT, padx=(0, 10))
            self.traversal_buttons.append(btn)

        # Separator before the utility buttons.
        tk.Frame(controls, bg="#D1D5DB", width=2).pack(
            side=tk.LEFT, fill=tk.Y, padx=(6, 14), pady=4
        )

        tk.Button(
            controls,
            text="Reset",
            fg=TITLE_COLOUR,
            bg="#E5E7EB",
            activebackground="#D1D5DB",
            command=self.reset,
            **button_style,
        ).pack(side=tk.LEFT, padx=(0, 10))

        if self.on_back is not None:
            tk.Button(
                controls,
                text="← Back",
                fg=TITLE_COLOUR,
                bg="#E5E7EB",
                activebackground="#D1D5DB",
                command=self.close_window,
                **button_style,
            ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            controls,
            text="Exit",
            fg="white",
            bg="#6B7280",
            activebackground="#4B5563",
            command=self.close_window,
            **button_style,
        ).pack(side=tk.LEFT)

        # ---- Practice feedback --------------------------------------
        self.feedback_label = tk.Label(
            main_frame,
            text="",
            font=("Segoe UI", 10, "bold"),
            fg="#B45309",
            bg=BG_COLOUR,
            anchor=tk.W,
            wraplength=900,
            justify=tk.LEFT,
        )
        self.feedback_label.pack(fill=tk.X, pady=(8, 0))

        # ---- Traversal output ---------------------------------------
        tk.Label(
            main_frame,
            text="Traversal Output",
            font=("Segoe UI", 12, "bold"),
            fg=TITLE_COLOUR,
            bg=BG_COLOUR,
            anchor=tk.W,
        ).pack(fill=tk.X, pady=(8, 0))

        # Read-only text panel for the traversal result.
        self.output_text = tk.Text(
            main_frame,
            height=4,
            font=("Consolas", 11),
            fg="#111827",
            bg=CARD_COLOUR,
            relief=tk.SUNKEN,
            bd=1,
            padx=12,
            pady=10,
            wrap=tk.WORD,
            state=tk.DISABLED,
        )
        self.output_text.pack(fill=tk.X, pady=(4, 0))
        self._show_output("No traversal selected yet.")

    # ----------------------------------------------------------
    # Tree drawing
    # ----------------------------------------------------------
    def _node_position(self, data):
        """Calculate the (x, y) canvas coordinates for a node value."""
        level = data.bit_length() - 1          # depth of the node.
        index_in_level = data - (1 << level)   # position among siblings.
        count_in_level = 1 << level            # number of nodes at this level.
        # Spacing halves at each higher level so every parent sits
        # exactly halfway between its two children.
        level_spacing = NODE_SPACING * (1 << (MAX_LEVEL - level))
        x = TREE_WIDTH / 2 + (index_in_level - (count_in_level - 1) / 2) * level_spacing
        y = NODE_RADIUS + 15 + level * LEVEL_HEIGHT
        return x, y

    def _draw_tree(self):
        """Draw connecting lines and node circles on the canvas."""
        # Draw lines first so nodes sit on top.
        for data in range(1, 16):
            px, py = self._node_position(data)
            for child_data in (2 * data, 2 * data + 1):
                cx, cy = self._node_position(child_data)
                self.canvas.create_line(
                    px, py + NODE_RADIUS, cx, cy - NODE_RADIUS,
                    fill=LINE_COLOUR, width=2,
                )

        # Draw the nodes.
        for data in range(1, 32):
            x, y = self._node_position(data)
            if data == 1:
                fill = ROOT_FILL
            elif data <= 15:
                fill = INTERNAL_FILL
            else:
                fill = LEAF_FILL

            circle = self.canvas.create_oval(
                x - NODE_RADIUS, y - NODE_RADIUS,
                x + NODE_RADIUS, y + NODE_RADIUS,
                fill=fill, outline="#FFFFFF", width=2,
            )
            label = self.canvas.create_text(
                x, y, text=str(data), fill=TEXT_COLOUR,
                font=("Segoe UI", 10, "bold"),
            )
            for item in (circle, label):
                self.canvas.tag_bind(
                    item, "<Button-1>",
                    lambda _event, value=data: self._on_node_click(value),
                )
            self.node_items[data] = {"oval": circle, "text": label, "base_fill": fill}

    # ----------------------------------------------------------
    # Manual traversal practice
    # ----------------------------------------------------------
    def _show_output(self, text):
        """Replace the contents of the read-only output panel."""
        self.output_text.configure(state=tk.NORMAL)
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert("1.0", text)
        self.output_text.configure(state=tk.DISABLED)

    def _set_feedback(self, text, colour="#B45309"):
        self.feedback_label.config(text=text, fg=colour)

    def _set_node_fill(self, data, fill):
        item = self.node_items.get(data)
        if item:
            self.canvas.itemconfigure(item["oval"], fill=fill)

    def _restore_node(self, data):
        item = self.node_items.get(data)
        if item:
            self.canvas.itemconfigure(item["oval"], fill=item["base_fill"])

    def _restore_all_nodes(self):
        for data in range(1, 32):
            self._restore_node(data)

    def _cancel_wrong_flash(self):
        if self.wrong_flash_after is not None:
            self.window.after_cancel(self.wrong_flash_after)
            self.wrong_flash_after = None
        self.wrong_flash_data = None

    def _sequence_for(self, name):
        """Return the expected traversal sequence and its rule text."""
        if name == "Pre-order":
            return preorder(root), "Root -> Left -> Right"
        if name == "In-order":
            return inorder(root), "Left -> Root -> Right"
        if name == "Post-order":
            return postorder(root), "Left -> Right -> Root"
        return levelorder(root), "Level by level, left to right"

    def start_traversal(self, name):
        """Start a manual traversal exercise for the chosen order."""
        try:
            sequence, rule = self._sequence_for(name)
        except Exception as exc:  # Graceful failure instead of crashing.
            self._set_feedback(f"Error starting {name}: {exc}", "#DC2626")
            return

        self._cancel_wrong_flash()
        self._restore_all_nodes()
        self.practice = {
            "name": name,
            "sequence": sequence,
            "index": 0,
            "rule": rule,
            "complete": False,
        }
        self.picked_order = []
        self.picked_set = set()
        self.wrong_count = 0
        self._update_progress_output()
        self._set_feedback(
            f"{name} selected. Click the nodes in the correct order.",
            "#1D4ED8",
        )

    def _reset_practice(self):
        self._cancel_wrong_flash()
        self.practice = None
        self.picked_order = []
        self.picked_set = set()
        self.wrong_count = 0
        self._restore_all_nodes()
        self._show_output("No traversal selected yet.")
        self._set_feedback("", SUBTITLE_COLOUR)

    def _update_progress_output(self):
        if self.practice is None:
            self._show_output("No traversal selected yet.")
            return

        name = self.practice["name"]
        rule = self.practice["rule"]
        picked = " ".join(map(str, self.picked_order)) or "(none yet)"
        self._show_output(
            f"{name} Traversal\n"
            f"Rule: {rule}\n"
            f"Your sequence: {picked}\n"
            f"Progress: {len(self.picked_order)}/31   "
            f"Wrong tries: {self.wrong_count}"
        )

    def _on_node_click(self, data):
        if self.practice is None:
            self._set_feedback("Select a traversal button first.", SUBTITLE_COLOUR)
            return
        if self.practice.get("complete"):
            self._set_feedback(
                "Traversal complete. Choose another traversal or Reset.",
                "#16A34A",
            )
            return

        expected = self.practice["sequence"][self.practice["index"]]
        if data == expected:
            self._handle_correct_pick(data)
        else:
            self._handle_wrong_pick(data)

    def _handle_correct_pick(self, data):
        self.picked_order.append(data)
        self.picked_set.add(data)
        self.practice["index"] += 1
        self._set_node_fill(data, VISITED_FILL)

        if self.practice["index"] >= len(self.practice["sequence"]):
            self._complete_traversal()
            return

        self._update_progress_output()
        self._set_feedback(f"Correct! Node {data} added. Pick the next node.",
                           "#16A34A")

    def _handle_wrong_pick(self, data):
        self.wrong_count += 1
        if data in self.picked_set:
            message = f"Node {data} was already visited. Wrong move — try again."
        else:
            message = (f"Wrong move! Node {data} is not next for "
                       f"{self.practice['name']}. Try again.")
        self._set_feedback(message, "#DC2626")
        self._update_progress_output()
        self._flash_wrong_node(data)

    def _flash_wrong_node(self, data):
        self._cancel_wrong_flash()
        self.wrong_flash_data = data
        self._set_node_fill(data, WRONG_FILL)
        self.wrong_flash_after = self.window.after(
            WRONG_FLASH_DELAY, self._restore_wrong_flash
        )

    def _restore_wrong_flash(self):
        data = self.wrong_flash_data
        self.wrong_flash_after = None
        self.wrong_flash_data = None
        if data is None:
            return
        if data in self.picked_set:
            self._set_node_fill(data, VISITED_FILL)
        else:
            self._restore_node(data)

    def _complete_traversal(self):
        self.practice["complete"] = True
        self._restore_all_nodes()
        for data in self.picked_order:
            self._set_node_fill(data, VISITED_FILL)
        sequence_text = " ".join(map(str, self.practice["sequence"]))
        self._show_output(
            f"{self.practice['name']} Traversal\n"
            f"Completed sequence: {sequence_text}\n"
            f"Correct picks: {len(self.picked_order)}   "
            f"Wrong tries: {self.wrong_count}"
        )
        self._set_feedback(
            f"Completed! {self.practice['name']} traversal finished with "
            f"{self.wrong_count} wrong tr{'y' if self.wrong_count == 1 else 'ies'}.",
            "#16A34A",
        )

    # ----------------------------------------------------------
    # Navigation and shutdown
    # ----------------------------------------------------------
    def close_window(self):
        """Return to the dashboard when launched from it, else close."""
        self._cancel_wrong_flash()
        if self.on_back is not None:
            self.on_back()
        else:
            self.window.destroy()
            if self._hidden_root is not None:
                self._hidden_root.destroy()
                self._hidden_root = None

    # ----------------------------------------------------------
    # Reset and shutdown
    # ----------------------------------------------------------
    def reset(self):
        """Cancel any pending flash and restore the initial state."""
        self._reset_practice()

    def run(self):
        self.window.mainloop()


# ============================================================
# 4. ENTRY POINT
# ============================================================

if __name__ == "__main__":
    app = BinaryTreeGUI()
    app.run()
