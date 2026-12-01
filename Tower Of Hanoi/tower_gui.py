from __future__ import annotations

import time
import tkinter as tk
from tkinter import messagebox, ttk

from hanoi_logic import (
    MAX_CALCULATOR_DISKS,
    MAX_VISUAL_DISKS,
    ROD_NAMES,
    final_rods,
    hanoi,
    initial_rods,
    total_moves,
    validate_positive_integer,
)


# ---------------------------------------------------------------------------
# Visual constants
# ---------------------------------------------------------------------------

BACKGROUND = "#F0F4F8"
NAVY = "#172554"
ROD_COLOR = "#475569"
TEXT_COLOR = "#334155"
MUTED_COLOR = "#64748B"
CARD_BORDER = "#D7DEE8"
CANVAS_BACKGROUND = "#FFFFFF"

START_COLOR = "#16A34A"
PAUSE_COLOR = "#EAB308"
RESUME_COLOR = "#2563EB"
RESET_COLOR = "#DC2626"
CLEAR_COLOR = "#64748B"

CANVAS_WIDTH = 760
CANVAS_HEIGHT = 500
BASE_Y = 430
ROD_TOP_Y = 80
ROD_X = (190, 380, 570)
ROD_WIDTH = 10
DISK_HEIGHT = 24
TRAVEL_Y = 52  # High enough for a disk to clear every rod while crossing.

MIN_DISK_WIDTH = 42
MAX_DISK_WIDTH = 150

DISK_COLORS = (
    "#EF4444",
    "#F97316",
    "#EAB308",
    "#22C55E",
    "#06B6D4",
    "#3B82F6",
    "#8B5CF6",
    "#EC4899",
    "#14B8A6",
    "#6366F1",
    "#84CC16",
    "#F59E0B",
)

SPEED_DURATIONS = {
    "Slow": 900.0,
    "Normal": 540.0,
    "Fast": 300.0,
}

STATUS_WAITING = "Waiting to Start"
STATUS_READY = "Ready"
STATUS_RUNNING = "Running"
STATUS_PAUSED = "Paused"
STATUS_COMPLETED = "Completed Successfully"


def _smoothstep(t: float) -> float:
    """Smooth 0..1 interpolation value for nicer disk movement."""
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


class TowerOfHanoiApp:
    """Main application class for the Tower of Hanoi simulator."""

    def __init__(self, on_back=None, parent=None) -> None:
        self.on_back = on_back
        self.root = tk.Tk() if parent is None else tk.Toplevel(parent)
        self.root.title("Tower of Hanoi Visual Simulator")
        self.root.geometry("1260x940")
        self.root.minsize(1200, 900)
        self.root.configure(bg=BACKGROUND)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # Puzzle/model state.  Rod lists are ordered from bottom to top.
        self.num_disks = 0
        self.rods: dict[str, list[int]] = {name: [] for name in ROD_NAMES}
        self.moves: list[tuple[int, str, str]] = []
        self.move_index = 0  # Number of completed moves / index of current move.
        self.status = STATUS_WAITING

        # Animation state.  ``progress`` is measured in stage units:
        # 0..1 upward, 1..2 horizontal, 2..3 downward.
        self.animation: dict[str, object] | None = None
        self.after_id: str | None = None

        self.disk_items: dict[int, tuple[int, int]] = {}
        self.speed_var = tk.StringVar(value="Normal")

        self._build_ui()
        self.draw_scene()
        self.update_information()
        self._update_controls()

    # ------------------------------------------------------------------
    # User interface construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self._build_header()

        body = tk.Frame(self.root, bg=BACKGROUND)
        body.pack(fill=tk.BOTH, expand=True, padx=24, pady=(0, 20))

        self.sidebar = tk.Frame(body, bg=BACKGROUND, width=310)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 18))
        self.sidebar.pack_propagate(False)

        self._build_config_card()
        self._build_info_card()
        self._build_controls_card()

        right_column = tk.Frame(body, bg=BACKGROUND)
        right_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_calculator_card(right_column)
        self._build_canvas_card(right_column)

    def _build_header(self) -> None:
        header = tk.Frame(self.root, bg=BACKGROUND)
        header.pack(fill=tk.X, padx=28, pady=(22, 8))

        if self.on_back is not None:
            tk.Button(
                header,
                text="← Back",
                command=self._go_back,
                font=("Segoe UI", 10, "bold"),
                bg="#475569",
                fg="white",
                activebackground="#334155",
                relief="flat",
                bd=0,
                padx=14,
                pady=6,
                cursor="hand2",
            ).pack(side=tk.RIGHT)

        tk.Label(
            header,
            text="TOWER OF HANOI",
            font=("Segoe UI", 28, "bold"),
            bg=BACKGROUND,
            fg=NAVY,
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Recursive Disk Movement Simulator",
            font=("Segoe UI", 14, "italic"),
            bg=BACKGROUND,
            fg=TEXT_COLOR,
        ).pack(anchor="w", pady=(2, 4))

        tk.Label(
            header,
            text=(
                "Explore how recursion solves the Tower of Hanoi puzzle through "
                "interactive disk movements."
            ),
            font=("Segoe UI", 10),
            bg=BACKGROUND,
            fg=MUTED_COLOR,
            wraplength=900,
            justify="left",
        ).pack(anchor="w")

    @staticmethod
    def _card(parent: tk.Widget) -> tk.Frame:
        return tk.Frame(
            parent,
            bg="white",
            highlightbackground=CARD_BORDER,
            highlightthickness=1,
        )

    @staticmethod
    def _card_title(parent: tk.Widget, text: str) -> None:
        tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg=NAVY,
        ).pack(anchor="w", padx=16, pady=(12, 6))

    def _build_config_card(self) -> None:
        card = self._card(self.sidebar)
        card.pack(fill=tk.X, pady=(0, 12))
        self._card_title(card, "DISK CONFIGURATION")

        inner = tk.Frame(card, bg="white")
        inner.pack(fill=tk.X, padx=16, pady=(0, 14))

        tk.Label(
            inner,
            text="Number of Disks",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg=TEXT_COLOR,
        ).pack(anchor="w", pady=(0, 6))

        self.disk_entry = tk.Entry(
            inner,
            font=("Segoe UI", 12),
            width=10,
            justify="center",
            relief="flat",
            bg="#F8FAFC",
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
            highlightcolor=NAVY,
        )
        self.disk_entry.pack(fill=tk.X, ipady=7, pady=(0, 12))
        self.disk_entry.insert(0, "5")

        self.display_button = self._make_button(
            inner,
            "Display Disks",
            self.display_disks,
            NAVY,
            "#1E3A8A",
        )
        self.display_button.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            inner,
            text="Animation Speed",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg=TEXT_COLOR,
        ).pack(anchor="w", pady=(0, 6))

        self.speed_box = ttk.Combobox(
            inner,
            textvariable=self.speed_var,
            values=tuple(SPEED_DURATIONS),
            state="readonly",
            width=9,
            font=("Segoe UI", 10),
        )
        self.speed_box.pack(anchor="w")
        self.speed_box.bind("<<ComboboxSelected>>", self._on_speed_change)

    def _build_info_card(self) -> None:
        card = self._card(self.sidebar)
        card.pack(fill=tk.X, pady=(0, 12))
        self._card_title(card, "SIMULATION INFORMATION")

        inner = tk.Frame(card, bg="white")
        inner.pack(fill=tk.X, padx=16, pady=(0, 14))

        rows = (
            ("Number of Disks", "num_disks"),
            ("Current Move", "current_move"),
            ("Total Moves", "total_moves"),
            ("Simulation Status", "status"),
        )

        self.info_labels: dict[str, tk.Label] = {}
        for row, (caption, key) in enumerate(rows):
            row_frame = tk.Frame(inner, bg="white")
            row_frame.grid(row=row, column=0, sticky="ew", pady=4)
            inner.grid_columnconfigure(0, weight=1)

            tk.Label(
                row_frame,
                text=caption,
                font=("Segoe UI", 10),
                bg="white",
                fg=MUTED_COLOR,
                anchor="w",
                width=16,
            ).pack(side=tk.LEFT)

            value = tk.Label(
                row_frame,
                text="—",
                font=("Segoe UI", 10, "bold"),
                bg="white",
                fg=NAVY,
                anchor="e",
            )
            value.pack(side=tk.RIGHT, fill=tk.X, expand=True)
            self.info_labels[key] = value

    def _build_controls_card(self) -> None:
        card = self._card(self.sidebar)
        card.pack(fill=tk.X, pady=(0, 12))
        self._card_title(card, "SIMULATION CONTROLS")

        inner = tk.Frame(card, bg="white")
        inner.pack(fill=tk.X, padx=16, pady=(0, 14))

        self.start_button = self._make_button(
            inner, "Start Simulation", self.start_simulation, START_COLOR, "#15803D"
        )
        self.pause_button = self._make_button(
            inner, "Pause", self.pause_simulation, PAUSE_COLOR, "#CA8A04"
        )
        self.resume_button = self._make_button(
            inner, "Resume", self.resume_simulation, RESUME_COLOR, "#1D4ED8"
        )
        self.reset_button = self._make_button(
            inner, "Reset", self.reset_simulation, RESET_COLOR, "#B91C1C"
        )
        self.clear_button = self._make_button(
            inner, "Clear", self.clear_simulation, CLEAR_COLOR, "#475569"
        )

        inner.grid_columnconfigure(0, weight=1, uniform="controls")
        inner.grid_columnconfigure(1, weight=1, uniform="controls")

        positions = {
            self.start_button: (0, 0),
            self.pause_button: (0, 1),
            self.resume_button: (1, 0),
            self.reset_button: (1, 1),
            self.clear_button: (2, 0),
        }
        for button, (row, column) in positions.items():
            columnspan = 2 if button is self.clear_button else 1
            button.grid(
                row=row,
                column=column,
                columnspan=columnspan,
                sticky="ew",
                padx=4,
                pady=4,
            )

    def _build_calculator_card(self, parent: tk.Widget) -> None:
        card = self._card(parent)
        card.pack(side=tk.BOTTOM, fill=tk.X, padx=18, pady=(0, 0))
        self._card_title(card, "MOVE CALCULATOR")

        inner = tk.Frame(card, bg="white")
        inner.pack(fill=tk.X, padx=16, pady=(0, 10))

        tk.Label(
            inner,
            text="Minimum moves required = 2^n - 1",
            font=("Segoe UI", 9, "italic"),
            bg="white",
            fg=MUTED_COLOR,
        ).pack(anchor="w", pady=(0, 4))

        controls = tk.Frame(inner, bg="white")
        controls.pack(fill=tk.X)

        tk.Label(
            controls,
            text="Disks",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg=TEXT_COLOR,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.calc_entry = tk.Entry(
            controls,
            font=("Segoe UI", 12),
            width=8,
            justify="center",
            relief="flat",
            bg="#F8FAFC",
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
            highlightcolor=NAVY,
        )
        self.calc_entry.pack(side=tk.LEFT, ipady=7)
        self.calc_entry.insert(0, "10")
        self.calc_entry.bind("<Return>", lambda _event: self.calculate_moves())

        self._make_button(
            controls,
            "Calculate",
            self.calculate_moves,
            NAVY,
            "#1E3A8A",
        ).pack(side=tk.LEFT, padx=(10, 0))

        result_box = tk.Frame(
            controls,
            bg="#F8FAFC",
            highlightbackground=CARD_BORDER,
            highlightthickness=1,
        )
        result_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(12, 0))

        self.calc_result = tk.Label(
            result_box,
            text="Enter a disk count, then press Calculate.",
            font=("Segoe UI", 10, "bold"),
            bg="#F8FAFC",
            fg=MUTED_COLOR,
            anchor="w",
            justify="left",
            wraplength=520,
        )
        self.calc_result.pack(fill=tk.X, padx=12, pady=6)

    def _build_canvas_card(self, parent: tk.Widget) -> None:
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)

        header = tk.Frame(card, bg="white")
        header.pack(fill=tk.X, padx=18, pady=(14, 8))

        tk.Label(
            header,
            text="Simulation View",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg=NAVY,
        ).pack(side=tk.LEFT)

        self.completion_label = tk.Label(
            header,
            text="",
            font=("Segoe UI", 10, "bold"),
            bg="#ECFDF5",
            fg="#15803D",
            anchor="e",
            justify="right",
            wraplength=620,
            padx=10,
            pady=3,
        )

        self.canvas = tk.Canvas(
            card,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            bg=CANVAS_BACKGROUND,
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
        )
        self.canvas.pack(padx=18, pady=(0, 12))

    @staticmethod
    def _make_button(
        parent: tk.Widget,
        text: str,
        command,
        color: str,
        hover_color: str,
    ) -> tk.Button:
        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=color,
            fg="white",
            activebackground=hover_color,
            activeforeground="white",
            disabledforeground="white",
            relief="flat",
            bd=0,
            padx=12,
            pady=8,
            cursor="hand2",
        )
        button.bind(
            "<Enter>",
            lambda event, b=button, hover=hover_color: b.configure(bg=hover),
        )
        button.bind(
            "<Leave>",
            lambda event, b=button, original=color: b.configure(bg=original),
        )
        return button

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------

    def draw_scene(self) -> None:
        """Redraw rods and every disk from the current logical rod model."""
        self.canvas.delete("all")
        self.disk_items = {}

        # Base and rods.
        self.canvas.create_rectangle(
            50,
            BASE_Y,
            710,
            BASE_Y + 12,
            fill=NAVY,
            outline=NAVY,
        )

        for x in ROD_X:
            self.canvas.create_rectangle(
                x - ROD_WIDTH // 2,
                ROD_TOP_Y,
                x + ROD_WIDTH // 2,
                BASE_Y,
                fill=ROD_COLOR,
                outline=ROD_COLOR,
            )

        # Disks are drawn after rods so they appear in front.
        for rod_index, rod_name in enumerate(ROD_NAMES):
            for stack_index, disk in enumerate(self.rods[rod_name]):
                self._create_disk_item(disk, ROD_X[rod_index], stack_index)

        # Rod labels below the base.
        for x, label in zip(ROD_X, ROD_NAMES):
            self.canvas.create_text(
                x,
                BASE_Y + 36,
                text=label,
                font=("Segoe UI", 11, "bold"),
                fill=NAVY,
            )

    def _create_disk_item(self, disk: int, x: float, stack_index: int) -> None:
        width = self._disk_width(disk)
        top = self._disk_top_y(stack_index)
        color = DISK_COLORS[(disk - 1) % len(DISK_COLORS)]

        rect = self.canvas.create_rectangle(
            x - width / 2,
            top,
            x + width / 2,
            top + DISK_HEIGHT,
            fill=color,
            outline="white",
            width=2,
        )
        text = self.canvas.create_text(
            x,
            top + DISK_HEIGHT / 2,
            text=str(disk),
            fill="white",
            font=("Segoe UI", 10, "bold"),
        )
        self.disk_items[disk] = (rect, text)

    def _disk_width(self, disk: int) -> float:
        if self.num_disks <= 1:
            return MAX_DISK_WIDTH
        ratio = (disk - 1) / (self.num_disks - 1)
        return MIN_DISK_WIDTH + (MAX_DISK_WIDTH - MIN_DISK_WIDTH) * ratio

    @staticmethod
    def _disk_top_y(stack_index: int) -> float:
        # Stack index 0 is the bottom disk.
        return BASE_Y - (stack_index + 1) * DISK_HEIGHT

    # ------------------------------------------------------------------
    # Recursive move generation and puzzle actions
    # ------------------------------------------------------------------

    def display_disks(self) -> None:
        """Validate input, reset the puzzle and place disks on Source."""
        if self.status in (STATUS_RUNNING, STATUS_PAUSED):
            messagebox.showwarning(
                "Simulation in Progress",
                "Pause or reset the simulation before changing the disk count.",
            )
            return

        try:
            n = validate_positive_integer(
                self.disk_entry.get(),
                maximum=MAX_VISUAL_DISKS,
                field_name="Number of disks",
            )
        except ValueError as exc:
            messagebox.showwarning("Invalid Input", str(exc))
            return

        self.num_disks = n
        self.rods = initial_rods(n)
        self.moves = hanoi(n)
        self.move_index = 0
        self.animation = None

        expected_moves = total_moves(n)
        if len(self.moves) != expected_moves:
            messagebox.showerror(
                "Algorithm Error",
                "The recursive algorithm did not produce the expected move count.",
            )
            return

        self.status = STATUS_READY
        self._hide_completion()
        self.draw_scene()
        self.update_information()
        self._update_controls()

    def start_simulation(self) -> None:
        """Start animating the recursively generated movement sequence."""
        if self.num_disks == 0 or not self.moves:
            messagebox.showwarning(
                "No Disks Displayed",
                "Enter a disk count and click Display Disks first.",
            )
            return

        if self.status == STATUS_RUNNING:
            messagebox.showinfo("Already Running", "The simulation is already running.")
            return
        if self.status == STATUS_PAUSED:
            messagebox.showinfo("Simulation Paused", "Click Resume to continue.")
            return
        if self.status == STATUS_COMPLETED:
            messagebox.showinfo(
                "Puzzle Complete",
                "Reset the puzzle before starting another simulation.",
            )
            return
        if self.status != STATUS_READY:
            return

        self.move_index = 0
        self.status = STATUS_RUNNING
        self._hide_completion()
        self._start_next_move()
        self.update_information()
        self._update_controls()

    def pause_simulation(self) -> None:
        """Pause the animation, preserving the exact current disk position."""
        if self.status != STATUS_RUNNING:
            messagebox.showinfo("Nothing to Pause", "The simulation is not running.")
            return

        self._cancel_scheduled_callback()
        animation = self.animation

        if animation is not None:
            elapsed_ms = (time.monotonic() - float(animation["last_time"])) * 1000.0
            stage_duration = float(animation["stage_duration"])
            animation["progress"] = min(
                float(animation["progress"]) + elapsed_ms / stage_duration,
                3.0,
            )

            if float(animation["progress"]) >= 3.0:
                self._finish_current_move()
                if self.move_index >= len(self.moves):
                    self._complete_simulation()
                    return
            else:
                self._render_animation()

        self.status = STATUS_PAUSED
        self.update_information()
        self._update_controls()

    def resume_simulation(self) -> None:
        """Resume from the stored animation progress without replaying moves."""
        if self.status != STATUS_PAUSED:
            messagebox.showinfo("Nothing to Resume", "The simulation is not paused.")
            return

        self.status = STATUS_RUNNING
        if self.animation is None:
            if self.move_index < len(self.moves):
                self._start_next_move()
            else:
                self._complete_simulation()
        else:
            self.animation["last_time"] = time.monotonic()
            self.after_id = self.root.after(20, self._animation_tick)

        self.update_information()
        self._update_controls()

    def reset_simulation(self) -> None:
        """Stop callbacks and restore all disks to the Source rod."""
        self._cancel_scheduled_callback()
        self.animation = None

        if self.num_disks > 0:
            self.rods = initial_rods(self.num_disks)
            self.move_index = 0
            self.status = STATUS_READY
        else:
            self.rods = {name: [] for name in ROD_NAMES}
            self.moves = []
            self.move_index = 0
            self.status = STATUS_WAITING

        self._hide_completion()
        self.draw_scene()
        self.update_information()
        self._update_controls()

    def clear_simulation(self) -> None:
        """Remove all disks and reset the simulator to its empty state."""
        self._cancel_scheduled_callback()
        self.animation = None
        self.num_disks = 0
        self.rods = {name: [] for name in ROD_NAMES}
        self.moves = []
        self.move_index = 0
        self.status = STATUS_WAITING

        self._hide_completion()
        self.draw_scene()
        self.update_information()
        self._update_controls()

    # ------------------------------------------------------------------
    # Animation engine
    # ------------------------------------------------------------------

    def _move_duration_ms(self) -> float:
        return SPEED_DURATIONS.get(self.speed_var.get(), SPEED_DURATIONS["Normal"])

    def _on_speed_change(self, _event=None) -> None:
        if self.animation is not None:
            self.animation["stage_duration"] = self._move_duration_ms() / 3.0

    def _start_next_move(self) -> None:
        """Validate and begin the next recursively generated movement."""
        if self.status != STATUS_RUNNING:
            return
        if self.move_index >= len(self.moves):
            self._complete_simulation()
            return

        disk, source, destination = self.moves[self.move_index]
        if not self._can_move(disk, source, destination):
            messagebox.showerror(
                "Invalid Move",
                f"The generated move of disk {disk} from {source} to "
                f"{destination} is not legal.",
            )
            self.reset_simulation()
            return

        # Capture the disk's current stack position before removing it from the
        # logical source stack.  The destination stack is updated only after the
        # physical animation lands.
        source_index = len(self.rods[source]) - 1
        start_top = self._disk_top_y(source_index)
        self.rods[source].pop()

        destination_index = len(self.rods[destination])
        end_top = self._disk_top_y(destination_index)

        self.animation = {
            "disk": disk,
            "source": source,
            "destination": destination,
            "src_x": float(ROD_X[ROD_NAMES.index(source)]),
            "dst_x": float(ROD_X[ROD_NAMES.index(destination)]),
            "start_top": start_top,
            "end_top": end_top,
            "travel_y": float(TRAVEL_Y),
            "width": self._disk_width(disk),
            "progress": 0.0,
            "stage_duration": self._move_duration_ms() / 3.0,
            "last_time": time.monotonic(),
        }

        self._render_animation()
        self.update_information()
        self.after_id = self.root.after(20, self._animation_tick)

    def _can_move(self, disk: int, source: str, destination: str) -> bool:
        if source not in self.rods or destination not in self.rods:
            return False
        if not self.rods[source] or self.rods[source][-1] != disk:
            return False
        if self.rods[destination] and disk >= self.rods[destination][-1]:
            return False
        return True

    def _animation_tick(self) -> None:
        if self.status != STATUS_RUNNING or self.animation is None:
            return

        self.after_id = None
        animation = self.animation
        now = time.monotonic()
        elapsed_ms = (now - float(animation["last_time"])) * 1000.0
        animation["last_time"] = now
        animation["progress"] = float(animation["progress"]) + elapsed_ms / float(
            animation["stage_duration"]
        )

        if float(animation["progress"]) >= 3.0:
            self._finish_current_move()
            if self.move_index < len(self.moves):
                self._start_next_move()
            else:
                self._complete_simulation()
        else:
            self._render_animation()
            self.after_id = self.root.after(20, self._animation_tick)

    def _render_animation(self) -> None:
        if self.animation is None:
            return
        x, top = self._animation_position(self.animation)
        self._place_moving_disk(self.animation, x, top)

    def _animation_position(self, animation: dict[str, object]) -> tuple[float, float]:
        progress = min(max(float(animation["progress"]), 0.0), 3.0)
        stage = int(progress)
        fraction = progress - stage
        eased = _smoothstep(fraction)

        src_x = float(animation["src_x"])
        dst_x = float(animation["dst_x"])
        start_top = float(animation["start_top"])
        travel_y = float(animation["travel_y"])
        end_top = float(animation["end_top"])

        if stage == 0:
            # Stage 1: move upward above the source stack.
            return src_x, start_top + (travel_y - start_top) * eased
        if stage == 1:
            # Stage 2: move horizontally toward the destination rod.
            return src_x + (dst_x - src_x) * eased, travel_y

        # Stage 3: descend onto the destination stack.
        return dst_x, travel_y + (end_top - travel_y) * eased

    def _place_moving_disk(
        self, animation: dict[str, object], x: float, top: float
    ) -> None:
        disk = int(animation["disk"])
        if disk not in self.disk_items:
            return

        width = float(animation["width"])
        rect, text = self.disk_items[disk]
        self.canvas.coords(
            rect,
            x - width / 2,
            top,
            x + width / 2,
            top + DISK_HEIGHT,
        )
        self.canvas.coords(text, x, top + DISK_HEIGHT / 2)

    def _finish_current_move(self) -> None:
        """Commit the animated disk to the destination stack."""
        animation = self.animation
        if animation is None:
            return

        disk = int(animation["disk"])
        destination = str(animation["destination"])

        if self.rods[destination] and disk >= self.rods[destination][-1]:
            messagebox.showerror(
                "Invalid Move",
                f"Disk {disk} cannot be placed on a smaller disk.",
            )
            self.reset_simulation()
            return

        self.rods[destination].append(disk)
        self.move_index += 1
        self.animation = None
        self.draw_scene()
        self.update_information()

    def _complete_simulation(self) -> None:
        """Verify the final arrangement and mark the puzzle as solved."""
        self.animation = None
        self.move_index = len(self.moves)
        self.status = STATUS_COMPLETED

        if self.rods != final_rods(self.num_disks):
            messagebox.showerror(
                "Puzzle Error",
                "The final arrangement does not match the solved Tower of Hanoi.",
            )
            self.reset_simulation()
            return

        self._show_completion()
        self.update_information()
        self._update_controls()

    # ------------------------------------------------------------------
    # Information, controls and calculator
    # ------------------------------------------------------------------

    @staticmethod
    def _format_count(value: int) -> str:
        return f"{value:,}"

    def update_information(self) -> None:
        total = len(self.moves)

        self.info_labels["num_disks"].configure(
            text=str(self.num_disks) if self.num_disks else "—"
        )
        self.info_labels["total_moves"].configure(
            text=self._format_count(total) if total else "—"
        )

        if self.status == STATUS_WAITING or not total:
            current_text = "—"
        elif self.status == STATUS_COMPLETED:
            current_text = f"{self._format_count(total)} / {self._format_count(total)}"
        elif self.status == STATUS_READY:
            current_text = f"0 / {self._format_count(total)}"
        else:
            current = min(self.move_index + 1, total)
            current_text = (
                f"{self._format_count(current)} / {self._format_count(total)}"
            )
        self.info_labels["current_move"].configure(text=current_text)

        self.info_labels["status"].configure(text=self.status)
        if self.status == STATUS_COMPLETED:
            self.info_labels["status"].configure(fg="#15803D")
        elif self.status == STATUS_PAUSED:
            self.info_labels["status"].configure(fg="#B45309")
        elif self.status == STATUS_RUNNING:
            self.info_labels["status"].configure(fg="#1D4ED8")
        else:
            self.info_labels["status"].configure(fg=NAVY)

    def _update_controls(self) -> None:
        busy = self.status in (STATUS_RUNNING, STATUS_PAUSED)
        has_puzzle = self.num_disks > 0 and bool(self.moves)

        self.disk_entry.configure(state=tk.DISABLED if busy else tk.NORMAL)
        self.display_button.configure(state=tk.DISABLED if busy else tk.NORMAL)

        self.start_button.configure(
            state=tk.NORMAL if self.status == STATUS_READY and has_puzzle else tk.DISABLED
        )
        self.pause_button.configure(
            state=tk.NORMAL if self.status == STATUS_RUNNING else tk.DISABLED
        )
        self.resume_button.configure(
            state=tk.NORMAL if self.status == STATUS_PAUSED else tk.DISABLED
        )
        self.reset_button.configure(
            state=tk.NORMAL if has_puzzle or self.status != STATUS_WAITING else tk.DISABLED
        )
        self.clear_button.configure(
            state=tk.NORMAL if has_puzzle or self.status != STATUS_WAITING else tk.DISABLED
        )
        self.speed_box.configure(state="readonly")

    def calculate_moves(self) -> None:
        """Calculate 2^n - 1 independently of the visual simulation."""
        try:
            n = validate_positive_integer(
                self.calc_entry.get(),
                maximum=MAX_CALCULATOR_DISKS,
                field_name="Number of disks",
            )
        except ValueError as exc:
            messagebox.showwarning("Invalid Input", str(exc))
            return

        moves = total_moves(n)
        self.calc_result.configure(
            text=(
                f"{n} disk{'s' if n != 1 else ''}: "
                f"{self._format_count(moves)} move{'s' if moves != 1 else ''}"
            ),
            fg=NAVY,
        )

    def _show_completion(self) -> None:
        self.completion_label.configure(
            text=(
                f"Solved: {self.num_disks} disks in "
                f"{self._format_count(len(self.moves))} moves"
            )
        )
        self.completion_label.pack(side=tk.RIGHT, padx=(12, 0))

    def _hide_completion(self) -> None:
        self.completion_label.configure(text="")
        self.completion_label.pack_forget()

    def _cancel_scheduled_callback(self) -> None:
        if self.after_id is not None:
            try:
                self.root.after_cancel(self.after_id)
            except tk.TclError:
                pass
            self.after_id = None

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def _go_back(self) -> None:
        if self.on_back is not None:
            self.on_back()
        else:
            self.root.destroy()

    def _on_close(self) -> None:
        self._go_back()

    # ------------------------------------------------------------------
    # Application lifecycle
    # ------------------------------------------------------------------

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    app = TowerOfHanoiApp()
    app.run()
