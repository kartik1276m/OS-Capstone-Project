"""A small desktop interface for the scheduling and paging simulator."""

import tkinter as tk
from tkinter import messagebox, ttk

from simulator import Process, replace_pages, schedule


NAVY = "#12213a"
BLUE = "#3366e8"
PALE_BLUE = "#eaf0ff"
PAGE_BG = "#f3f6fb"
TEXT = "#18243a"
MUTED = "#718096"
BORDER = "#e1e7f0"
WHITE = "#ffffff"
GREEN = "#13a681"
ORANGE = "#e58a2b"
RED = "#d84b5b"


class SimulatorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("OS Lab | Scheduling & Memory")
        self.root.geometry("1180x790")
        self.root.minsize(1000, 700)
        self.root.configure(bg=PAGE_BG)

        self.processes: list[Process] = []
        self.timeline = []
        self.algorithm = tk.StringVar(value="Round Robin")
        self.replacer = tk.StringVar(value="LRU")
        self.quantum = tk.IntVar(value=2)
        self.frame_count = tk.IntVar(value=3)

        self._set_style()
        self._build_header()
        self._build_body()
        self.algorithm.trace_add("write", self._update_quantum_state)
        self.load_demo(run_now=True)

    def _set_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=PAGE_BG)
        style.configure("TLabel", background=WHITE, foreground=TEXT,
                        font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background=WHITE, foreground=MUTED,
                        font=("Segoe UI", 9))
        style.configure("Heading.TLabel", background=WHITE, foreground=TEXT,
                        font=("Segoe UI Semibold", 12))
        style.configure("TCombobox", padding=6, fieldbackground=WHITE,
                        background=WHITE, foreground=TEXT)
        style.map("TCombobox", fieldbackground=[("readonly", WHITE)])
        style.configure("TSpinbox", padding=5, fieldbackground=WHITE,
                        background=WHITE, foreground=TEXT)
        style.configure("Treeview", background=WHITE, fieldbackground=WHITE,
                        foreground=TEXT, rowheight=29, borderwidth=0,
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#f2f5fa",
                        foreground="#52627a", relief="flat",
                        font=("Segoe UI Semibold", 9), padding=(8, 7))
        style.map("Treeview", background=[("selected", PALE_BLUE)],
                  foreground=[("selected", TEXT)])
        style.configure("TNotebook", background=WHITE, borderwidth=0)
        style.configure("TNotebook.Tab", background="#f2f5fa", foreground=MUTED,
                        padding=(15, 9), font=("Segoe UI Semibold", 9))
        style.map("TNotebook.Tab", background=[("selected", WHITE)],
                  foreground=[("selected", BLUE)])

    def _build_header(self):
        header = tk.Frame(self.root, bg=NAVY, height=92)
        header.pack(fill="x")
        header.pack_propagate(False)

        title_area = tk.Frame(header, bg=NAVY)
        title_area.pack(side="left", padx=28, pady=17)
        tk.Label(title_area, text="OS LAB", bg=NAVY, fg="#83a9ff",
                 font=("Segoe UI Semibold", 9)).pack(anchor="w")
        tk.Label(title_area, text="Scheduling & Memory Simulator", bg=NAVY,
                 fg=WHITE, font=("Segoe UI Semibold", 19)).pack(anchor="w")

        tk.Label(header, text="PROCESS SCHEDULING  /  PAGING", bg=NAVY,
                 fg="#b7c5db", font=("Segoe UI", 9)).pack(side="right", padx=28)

    def _build_body(self):
        body = tk.Frame(self.root, bg=PAGE_BG)
        body.pack(fill="both", expand=True, padx=22, pady=18)
        body.grid_columnconfigure(0, weight=0, minsize=350)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        self._build_setup(body)
        self._build_results(body)

    def _card(self, parent, **grid_options):
        frame = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER,
                         highlightthickness=1)
        frame.grid(**grid_options)
        return frame

    def _build_setup(self, parent):
        panel = self._card(parent, row=0, column=0, sticky="nsew", padx=(0, 14))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(6, weight=1)

        tk.Label(panel, text="Simulation setup", bg=WHITE, fg=TEXT,
                 font=("Segoe UI Semibold", 15)).grid(row=0, column=0,
                 sticky="w", padx=18, pady=(17, 2))
        tk.Label(panel, text="Choose algorithms and prepare a workload.", bg=WHITE,
                 fg=MUTED, font=("Segoe UI", 9)).grid(row=1, column=0,
                 sticky="w", padx=18, pady=(0, 14))

        controls = tk.Frame(panel, bg=WHITE)
        controls.grid(row=2, column=0, sticky="ew", padx=18)
        controls.grid_columnconfigure(1, weight=1)

        self._field_label(controls, "CPU scheduler", 0, 0)
        self.scheduler_box = ttk.Combobox(controls, textvariable=self.algorithm,
            values=("FCFS", "SJF", "Round Robin"), state="readonly", width=16)
        self.scheduler_box.grid(row=0, column=1, sticky="ew", pady=4)

        self._field_label(controls, "RR quantum", 1, 0)
        self.quantum_box = ttk.Spinbox(controls, from_=1, to=99,
            textvariable=self.quantum, width=6)
        self.quantum_box.grid(row=1, column=1, sticky="w", pady=4)

        self._field_label(controls, "Replacement", 2, 0)
        ttk.Combobox(controls, textvariable=self.replacer,
            values=("FIFO", "LRU"), state="readonly", width=16).grid(
                row=2, column=1, sticky="ew", pady=4)

        self._field_label(controls, "Memory frames", 3, 0)
        ttk.Spinbox(controls, from_=1, to=32, textvariable=self.frame_count,
                    width=6).grid(row=3, column=1, sticky="w", pady=4)

        tk.Frame(panel, bg=BORDER, height=1).grid(row=3, column=0,
            sticky="ew", padx=18, pady=14)
        section = tk.Frame(panel, bg=WHITE)
        section.grid(row=4, column=0, sticky="ew", padx=18)
        tk.Label(section, text="Processes", bg=WHITE, fg=TEXT,
                 font=("Segoe UI Semibold", 11)).pack(side="left")
        tk.Label(section, text="one page reference per CPU tick", bg=WHITE,
                 fg=MUTED, font=("Segoe UI", 8)).pack(side="right")

        table_wrap = tk.Frame(panel, bg=WHITE)
        table_wrap.grid(row=6, column=0, sticky="nsew", padx=18, pady=(8, 6))
        table_wrap.grid_columnconfigure(0, weight=1)
        table_wrap.grid_rowconfigure(0, weight=1)
        self.process_tree = ttk.Treeview(table_wrap,
            columns=("pid", "arrival", "burst", "pages"), show="headings", height=8)
        for column, title, width in (
            ("pid", "PID", 42), ("arrival", "Arrival", 58),
            ("burst", "Burst", 52), ("pages", "Page refs", 145),
        ):
            self.process_tree.heading(column, text=title)
            self.process_tree.column(column, width=width,
                anchor="center" if column != "pages" else "w", stretch=column == "pages")
        self.process_tree.grid(row=0, column=0, sticky="nsew")
        process_scroll = ttk.Scrollbar(table_wrap, orient="vertical",
                                      command=self.process_tree.yview)
        process_scroll.grid(row=0, column=1, sticky="ns")
        self.process_tree.configure(yscrollcommand=process_scroll.set)

        actions = tk.Frame(panel, bg=WHITE)
        actions.grid(row=7, column=0, sticky="ew", padx=18, pady=(0, 10))
        self._button(actions, "＋ Add process", self.add_process,
                     bg="#edf2ff", fg=BLUE).pack(side="left")
        self._button(actions, "Remove", self.remove_process,
                     bg="#f5f7fa", fg="#53627a").pack(side="right")

        footer = tk.Frame(panel, bg=WHITE)
        footer.grid(row=8, column=0, sticky="ew", padx=18, pady=(2, 17))
        self._button(footer, "Load demo", self.load_demo,
                     bg="#edf2ff", fg=BLUE).pack(side="left", fill="x", expand=True)
        self._button(footer, "Run simulation", self.run_simulation,
                     bg=BLUE, fg=WHITE).pack(side="left", fill="x", expand=True, padx=(8, 0))

    def _field_label(self, parent, text, row, column):
        tk.Label(parent, text=text, bg=WHITE, fg="#53627a",
                 font=("Segoe UI", 9)).grid(row=row, column=column,
                 sticky="w", padx=(0, 12), pady=4)

    def _button(self, parent, text, command, bg, fg):
        return tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
            activebackground=bg, activeforeground=fg, relief="flat", bd=0,
            padx=12, pady=9, cursor="hand2", font=("Segoe UI Semibold", 9))

    def _build_results(self, parent):
        results = tk.Frame(parent, bg=PAGE_BG)
        results.grid(row=0, column=1, sticky="nsew")
        results.grid_columnconfigure(0, weight=1)
        results.grid_rowconfigure(2, weight=1)

        intro = tk.Frame(results, bg=PAGE_BG)
        intro.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        tk.Label(intro, text="Simulation results", bg=PAGE_BG, fg=TEXT,
                 font=("Segoe UI Semibold", 15)).pack(anchor="w")
        tk.Label(intro, text="See how CPU choices affect waiting time and memory faults.",
                 bg=PAGE_BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 0))

        metrics = tk.Frame(results, bg=PAGE_BG)
        metrics.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        for index in range(3):
            metrics.grid_columnconfigure(index, weight=1, uniform="metrics")
        self.metric_vars = {
            "waiting": tk.StringVar(value="—"),
            "turnaround": tk.StringVar(value="—"),
            "faults": tk.StringVar(value="—"),
        }
        self._metric_card(metrics, 0, "AVG. WAITING", self.metric_vars["waiting"], BLUE)
        self._metric_card(metrics, 1, "AVG. TURNAROUND", self.metric_vars["turnaround"], GREEN)
        self._metric_card(metrics, 2, "PAGE FAULTS", self.metric_vars["faults"], ORANGE)

        content = tk.Frame(results, bg=PAGE_BG)
        content.grid(row=2, column=0, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=0)
        content.grid_rowconfigure(1, weight=1)

        timeline_card = self._card(content, row=0, column=0, sticky="ew", pady=(0, 12))
        timeline_card.grid_columnconfigure(0, weight=1)
        tk.Label(timeline_card, text="CPU timeline", bg=WHITE, fg=TEXT,
                 font=("Segoe UI Semibold", 11)).grid(row=0, column=0,
                 sticky="w", padx=16, pady=(13, 0))
        tk.Label(timeline_card, text="Each block shows which process owns the CPU.",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 8)).grid(row=1, column=0,
                 sticky="w", padx=16, pady=(2, 6))
        self.timeline_canvas = tk.Canvas(timeline_card, bg=WHITE, height=138,
            highlightthickness=0, bd=0)
        self.timeline_canvas.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 8))
        self.timeline_canvas.bind("<Configure>", lambda _event: self.draw_timeline())

        data_card = self._card(content, row=1, column=0, sticky="nsew")
        data_card.grid_columnconfigure(0, weight=1)
        data_card.grid_rowconfigure(0, weight=1)
        self.tabs = ttk.Notebook(data_card)
        self.tabs.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        process_tab = tk.Frame(self.tabs, bg=WHITE)
        self.tabs.add(process_tab, text="Process metrics")
        self._build_result_tree(process_tab, "process")

        memory_tab = tk.Frame(self.tabs, bg=WHITE)
        self.tabs.add(memory_tab, text="Page trace")
        self._build_result_tree(memory_tab, "memory")

    def _metric_card(self, parent, column, title, value, color):
        card = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER,
                        highlightthickness=1)
        card.grid(row=0, column=column, sticky="ew",
                  padx=(0 if column == 0 else 6, 0 if column == 2 else 6))
        tk.Frame(card, bg=color, height=3).pack(fill="x")
        tk.Label(card, text=title, bg=WHITE, fg=MUTED,
                 font=("Segoe UI Semibold", 8)).pack(anchor="w", padx=12, pady=(9, 1))
        tk.Label(card, textvariable=value, bg=WHITE, fg=TEXT,
                 font=("Segoe UI Semibold", 17)).pack(anchor="w", padx=12, pady=(0, 9))

    def _build_result_tree(self, parent, kind):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)
        if kind == "process":
            columns = (("pid", "PID", 55), ("arrival", "Arrival", 75),
                ("burst", "Burst", 70), ("finish", "Finish", 75),
                ("waiting", "Waiting", 80), ("turnaround", "Turnaround", 95))
            self.result_tree = ttk.Treeview(parent, columns=tuple(c[0] for c in columns),
                                           show="headings")
            for key, title, width in columns:
                self.result_tree.heading(key, text=title)
                self.result_tree.column(key, width=width, anchor="center")
            self.result_tree.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        else:
            columns = (("step", "Step", 55), ("page", "Page", 65),
                       ("frames", "Frames after access", 240), ("result", "Result", 90))
            self.memory_tree = ttk.Treeview(parent, columns=tuple(c[0] for c in columns),
                                           show="headings")
            for key, title, width in columns:
                self.memory_tree.heading(key, text=title)
                self.memory_tree.column(key, width=width, anchor="center")
            self.memory_tree.tag_configure("Fault", foreground=RED)
            self.memory_tree.tag_configure("Hit", foreground=GREEN)
            self.memory_tree.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        tree = self.result_tree if kind == "process" else self.memory_tree
        scroll = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        scroll.grid(row=0, column=1, sticky="ns", pady=6)
        tree.configure(yscrollcommand=scroll.set)

    def _update_quantum_state(self, *_args):
        self.quantum_box.configure(state="normal" if self.algorithm.get() == "Round Robin" else "disabled")

    def refresh_process_list(self):
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        for process in self.processes:
            pages = ", ".join(str(page) for page in process.pages)
            self.process_tree.insert("", "end", iid=str(process.pid), values=(
                f"P{process.pid}", process.arrival, process.burst, pages))

    def load_demo(self, run_now=False):
        self.processes = [
            Process(1, 0, 5, [1, 2, 1, 3, 2]),
            Process(2, 1, 3, [2, 3, 2]),
            Process(3, 2, 4, [4, 1, 4, 2]),
        ]
        self.algorithm.set("Round Robin")
        self.quantum.set(2)
        self.replacer.set("LRU")
        self.frame_count.set(3)
        self.refresh_process_list()
        if run_now:
            self.root.after(120, self.run_simulation)

    def clear_processes(self):
        self.processes.clear()
        self.refresh_process_list()
        self.clear_results()

    def clear_results(self):
        for tree in (self.result_tree, self.memory_tree):
            for item in tree.get_children():
                tree.delete(item)
        for variable in self.metric_vars.values():
            variable.set("—")
        self.timeline = []
        self.draw_timeline()

    def remove_process(self):
        selected = self.process_tree.selection()
        if not selected:
            messagebox.showinfo("Remove process", "Select a process in the list first.")
            return
        selected_pids = {int(item) for item in selected}
        self.processes = [p for p in self.processes if p.pid not in selected_pids]
        self.refresh_process_list()

    def add_process(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add process")
        dialog.configure(bg=WHITE)
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.geometry("390x320")

        tk.Label(dialog, text="Add a process", bg=WHITE, fg=TEXT,
                 font=("Segoe UI Semibold", 15)).pack(anchor="w", padx=22, pady=(20, 3))
        tk.Label(dialog, text="Provide one page number for each CPU tick.", bg=WHITE,
                 fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=22, pady=(0, 14))

        fields = tk.Frame(dialog, bg=WHITE)
        fields.pack(fill="x", padx=22)
        values = {"Arrival time": tk.StringVar(value="0"),
                  "CPU burst": tk.StringVar(value="4"),
                  "Page references": tk.StringVar(value="1, 2, 1, 3")}
        for row, (label, variable) in enumerate(values.items()):
            tk.Label(fields, text=label, bg=WHITE, fg="#53627a",
                     font=("Segoe UI", 9)).grid(row=row, column=0, sticky="w", pady=6)
            ttk.Entry(fields, textvariable=variable, width=28).grid(
                row=row, column=1, sticky="ew", padx=(14, 0), pady=6)
        fields.grid_columnconfigure(1, weight=1)

        def save():
            try:
                arrival = int(values["Arrival time"].get())
                burst = int(values["CPU burst"].get())
                page_text = values["Page references"].get().replace(",", " ").replace(";", " ")
                pages = [int(part) for part in page_text.split()]
                if arrival < 0 or burst < 1 or len(pages) != burst or any(page < 0 for page in pages):
                    raise ValueError
            except ValueError:
                messagebox.showerror("Check process details",
                    "Arrival must be 0 or more, burst must be positive, and page references "
                    "must contain exactly one non-negative number per CPU tick.", parent=dialog)
                return

            pid = max((process.pid for process in self.processes), default=0) + 1
            self.processes.append(Process(pid, arrival, burst, pages))
            self.refresh_process_list()
            dialog.destroy()

        self._button(dialog, "Add process", save, bg=BLUE, fg=WHITE).pack(
            anchor="e", padx=22, pady=18)
        dialog.bind("<Return>", lambda _event: save())

    def run_simulation(self):
        if not self.processes:
            messagebox.showinfo("No processes", "Load the demo or add at least one process.")
            return
        try:
            frame_count = int(self.frame_count.get())
            quantum = int(self.quantum.get())
            if frame_count < 1 or quantum < 1:
                raise ValueError
        except (ValueError, tk.TclError):
            messagebox.showerror("Invalid settings", "Frames and quantum must be positive whole numbers.")
            return

        self.clear_results()
        self.timeline, results = schedule(self.processes, self.algorithm.get(), quantum)
        waiting_values = []
        turnaround_values = []
        for result in sorted(results, key=lambda item: item["pid"]):
            turnaround = result["finish"] - result["arrival"]
            waiting = turnaround - result["burst"]
            waiting_values.append(waiting)
            turnaround_values.append(turnaround)
            self.result_tree.insert("", "end", values=(
                f"P{result['pid']}", result["arrival"], result["burst"],
                result["finish"], waiting, turnaround))

        process_by_id = {process.pid: process for process in self.processes}
        used = {process.pid: 0 for process in self.processes}
        references = []
        for pid, start, end in self.timeline:
            if pid is None:
                continue
            for _ in range(end - start):
                references.append(process_by_id[pid].pages[used[pid]])
                used[pid] += 1

        rows, faults = replace_pages(references, frame_count, self.replacer.get())
        for step, (page, frames, result) in enumerate(rows, start=1):
            frame_text = "   ".join("–" if value is None else str(value) for value in frames)
            self.memory_tree.insert("", "end", values=(step, page, frame_text, result), tags=(result,))

        self.metric_vars["waiting"].set(f"{sum(waiting_values) / len(waiting_values):.1f} ticks")
        self.metric_vars["turnaround"].set(f"{sum(turnaround_values) / len(turnaround_values):.1f} ticks")
        self.metric_vars["faults"].set(f"{faults} / {len(references)}")
        self.draw_timeline()

    def draw_timeline(self):
        canvas = getattr(self, "timeline_canvas", None)
        if canvas is None:
            return
        canvas.delete("all")
        if not self.timeline:
            canvas.create_text(20, 60, anchor="w", text="Run a simulation to draw the CPU timeline.",
                               fill=MUTED, font=("Segoe UI", 10))
            return

        width = max(canvas.winfo_width(), 400)
        total = max(segment[2] for segment in self.timeline)
        left, right = 28, width - 24
        usable = right - left
        y1, y2 = 34, 82
        colors = ("#4e73df", "#13a681", "#e58a2b", "#8b62d9",
                  "#d84b5b", "#179ab2", "#6a8f42")
        for pid, start, end in self.timeline:
            x1 = left + usable * start / total
            x2 = left + usable * end / total
            color = "#dfe5ee" if pid is None else colors[(pid - 1) % len(colors)]
            canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=WHITE, width=2)
            label = "Idle" if pid is None else f"P{pid}"
            if x2 - x1 > 28:
                canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=label,
                    fill=TEXT if pid is None else WHITE, font=("Segoe UI Semibold", 9))
            canvas.create_line(x1, y2 + 1, x1, y2 + 7, fill="#aab5c5")
            canvas.create_text(x1, y2 + 10, anchor="n", text=str(start),
                               fill=MUTED, font=("Segoe UI", 8))
        canvas.create_line(right, y2 + 1, right, y2 + 7, fill="#aab5c5")
        canvas.create_text(right, y2 + 10, anchor="n", text=str(total),
                           fill=MUTED, font=("Segoe UI", 8))


def main():
    root = tk.Tk()
    SimulatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
