import tkinter as tk
from tkinter import filedialog
import json
import sys
import os
import importlib.util
import threading
from io import StringIO

BG = "#1e1e1e"
FG = "#e0e0e0"
ACCENT = "#0078d4"
CARD_BG = "#2d2d2d"
CARD_HOVER = "#383838"
INPUT_BG = "#3c3c3c"
OUTPUT_BG = "#0d0d0d"
SUBTLE = "#888888"


class ToolLauncherApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("GameDev Scrapbox Tools")
        self.root.geometry("900x680")
        self.root.configure(bg=BG)

        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools_config.json")
        with open(config_path, "r", encoding="utf-8") as f:
            self.tools = json.load(f)

        self.container = tk.Frame(self.root, bg=BG)
        self.container.pack(fill="both", expand=True)

        self.current_output_text = None
        self._show_tool_list()

    def _clear(self):
        for w in self.container.winfo_children():
            w.destroy()
        self.current_output_text = None

    # â”€â”€â”€ Tool List Screen â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

    def _show_tool_list(self):
        self._clear()

        canvas = tk.Canvas(self.container, bg=BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.container, orient="vertical", command=canvas.yview)
        frame = tk.Frame(canvas, bg=BG)

        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        header = tk.Label(frame, text="GameDev Scrapbox Tools",
                          font=("Segoe UI", 20, "bold"), bg=BG, fg=FG)
        header.pack(pady=(25, 5))

        subtitle = tk.Label(frame, text="Select a tool to get started",
                            font=("Segoe UI", 10), bg=BG, fg=SUBTLE)
        subtitle.pack(pady=(0, 20))

        for tool in self.tools:
            card = tk.Frame(frame, bg=CARD_BG, padx=16, pady=12, cursor="hand2")
            card.pack(fill="x", padx=35, pady=5)

            name_lbl = tk.Label(card, text=tool["name"], font=("Segoe UI", 13, "bold"),
                                bg=CARD_BG, fg=FG, anchor="w")
            name_lbl.pack(fill="x")

            desc_lbl = tk.Label(card, text=tool["description"], font=("Segoe UI", 9),
                                bg=CARD_BG, fg="#aaaaaa", anchor="w", wraplength=700)
            desc_lbl.pack(fill="x", pady=(3, 0))

            for w in (card, name_lbl, desc_lbl):
                w.bind("<Button-1>", lambda e, t=tool: self._show_tool(t))

            def on_enter(e, c=card):
                c.configure(bg=CARD_HOVER)
                for ch in c.winfo_children():
                    if isinstance(ch, tk.Label):
                        ch.configure(bg=CARD_HOVER)

            def on_leave(e, c=card):
                c.configure(bg=CARD_BG)
                for ch in c.winfo_children():
                    if isinstance(ch, tk.Label):
                        ch.configure(bg=CARD_BG)

            card.bind("<Enter>", on_enter)
            card.bind("<Leave>", on_leave)
            for ch in (name_lbl, desc_lbl):
                ch.bind("<Enter>", on_enter)
                ch.bind("<Leave>", on_leave)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bind mousewheel for scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def _bind_mousewheel(event):
            canvas.bind_all("<MouseWheel>", _on_mousewheel)

        def _unbind_mousewheel(event):
            canvas.unbind_all("<MouseWheel>")

        canvas.bind("<Enter>", _bind_mousewheel)
        canvas.bind("<Leave>", _unbind_mousewheel)

    # â”€â”€â”€ Tool Runner Screen â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

    def _show_tool(self, tool):
        self._clear()

        # Top bar
        top = tk.Frame(self.container, bg=BG)
        top.pack(fill="x", padx=18, pady=(12, 0))

        back_btn = tk.Button(top, text="\u2190 Back to tools", font=("Segoe UI", 10),
                             bg=BG, fg=ACCENT, bd=0, cursor="hand2",
                             activebackground=BG, activeforeground="#4da6ff",
                             command=self._show_tool_list)
        back_btn.pack(side="left")

        name_lbl = tk.Label(self.container, text=tool["name"],
                            font=("Segoe UI", 17, "bold"), bg=BG, fg=FG, anchor="w")
        name_lbl.pack(fill="x", padx=18, pady=(8, 0))

        desc_lbl = tk.Label(self.container, text=tool["description"],
                            font=("Segoe UI", 9), bg=BG, fg="#aaaaaa", anchor="w",
                            wraplength=820)
        desc_lbl.pack(fill="x", padx=18, pady=(2, 8))

        sep = tk.Frame(self.container, height=1, bg="#3c3c3c")
        sep.pack(fill="x", padx=18)

        # Scrollable params area
        p_canvas = tk.Canvas(self.container, bg=BG, highlightthickness=0)
        p_scroll = tk.Scrollbar(self.container, orient="vertical", command=p_canvas.yview)
        p_frame = tk.Frame(p_canvas, bg=BG)
        p_frame.bind("<Configure>", lambda e: p_canvas.configure(scrollregion=p_canvas.bbox("all")))
        p_canvas.create_window((0, 0), window=p_frame, anchor="nw")
        p_canvas.configure(yscrollcommand=p_scroll.set)

        p_canvas.pack(side="left", fill="both", expand=True, padx=18, pady=10)
        p_scroll.pack(side="right", fill="y", pady=10)

        widgets = {}
        for p in tool["params"]:
            self._build_param(p_frame, p, widgets)

        # Run button
        run_btn = tk.Button(self.container, text="\u25b6 Run Tool", font=("Segoe UI", 11, "bold"),
                            bg=ACCENT, fg="white", bd=0, padx=22, pady=7, cursor="hand2",
                            activebackground="#1a8ad4", activeforeground="white",
                            command=lambda: self._run_tool(tool, widgets))
        run_btn.pack(pady=(3, 8))

        # Output area
        out_lbl = tk.Label(self.container, text="Output:", font=("Segoe UI", 9, "bold"),
                           bg=BG, fg=SUBTLE, anchor="w")
        out_lbl.pack(fill="x", padx=18)

        out_frame = tk.Frame(self.container, bg=OUTPUT_BG,
                             highlightbackground="#3c3c3c", highlightthickness=1)
        out_frame.pack(fill="both", expand=True, padx=18, pady=(3, 15))

        self.current_output_text = tk.Text(out_frame, bg=OUTPUT_BG, fg="#cccccc",
                                           font=("Consolas", 9), bd=0, padx=8, pady=8,
                                           wrap="word", state="disabled")
        self.current_output_text.pack(fill="both", expand=True)

        # Mousewheel for param canvas
        def _on_mw(event):
            p_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def _bind_mw(event):
            p_canvas.bind_all("<MouseWheel>", _on_mw)

        def _unbind_mw(event):
            p_canvas.unbind_all("<MouseWheel>")

        p_canvas.bind("<Enter>", _bind_mw)
        p_canvas.bind("<Leave>", _unbind_mw)

    def _build_param(self, parent, pdef, widgets):
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", pady=4)

        lbl = tk.Label(row, text=pdef["label"], font=("Segoe UI", 10),
                       bg=BG, fg=FG, width=28, anchor="w")
        lbl.pack(side="left")

        ptype = pdef["type"]

        if ptype == "folder":
            var = tk.StringVar()
            btn = tk.Button(row, textvariable=var, font=("Segoe UI", 9),
                            bg="#444", fg=FG, bd=0, cursor="hand2", padx=10, pady=4,
                            activebackground="#555", anchor="w",
                            command=lambda: self._pick_folder(var))
            var.set("Select folder...")
            btn.pack(side="left", fill="x", expand=True)
            widgets[pdef["name"]] = var

        elif ptype == "file":
            var = tk.StringVar()
            btn = tk.Button(row, textvariable=var, font=("Segoe UI", 9),
                            bg="#444", fg=FG, bd=0, cursor="hand2", padx=10, pady=4,
                            activebackground="#555", anchor="w",
                            command=lambda: self._pick_file(var))
            var.set("Select file...")
            btn.pack(side="left", fill="x", expand=True)
            widgets[pdef["name"]] = var

        elif ptype == "text":
            var = tk.StringVar(value=pdef.get("default", ""))
            ent = tk.Entry(row, textvariable=var, bg=INPUT_BG, fg=FG,
                           font=("Segoe UI", 9), bd=0, insertbackground=FG, width=38)
            ent.pack(side="left")
            widgets[pdef["name"]] = var

        elif ptype == "int":
            var = tk.IntVar(value=pdef.get("default", 0))
            mn = pdef.get("min", 0)
            mx = pdef.get("max", 999999)
            sp = tk.Spinbox(row, from_=mn, to=mx, textvariable=var,
                            bg=INPUT_BG, fg=FG, font=("Segoe UI", 9), bd=0,
                            buttonbackground="#444", width=8, justify="center")
            sp.pack(side="left")
            widgets[pdef["name"]] = var

        elif ptype == "int_or_none":
            auto = tk.BooleanVar(value=pdef.get("auto", True))
            ival = tk.IntVar(value=0)

            cb = tk.Checkbutton(row, text="Auto", variable=auto,
                                bg=BG, fg=FG, selectcolor=BG,
                                font=("Segoe UI", 9), cursor="hand2",
                                activebackground=BG, activeforeground=FG)
            cb.pack(side="left")

            sp = tk.Spinbox(row, from_=1, to=999999, textvariable=ival,
                            bg=INPUT_BG, fg=FG, font=("Segoe UI", 9), bd=0,
                            buttonbackground="#444", width=8, justify="center")
            sp.pack(side="left", padx=(5, 0))

            def toggle(*_):
                sp.configure(state="disabled" if auto.get() else "normal")
            auto.trace_add("write", toggle)
            toggle()

            widgets[pdef["name"]] = (auto, ival)

    # â”€â”€â”€ Execution â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

    def _run_tool(self, tool, widgets):
        kw = {}
        for p in tool["params"]:
            w = widgets[p["name"]]
            if p["type"] == "int_or_none":
                a, i = w
                kw[p["name"]] = None if a.get() else i.get()
            else:
                kw[p["name"]] = w.get() if hasattr(w, "get") else w

        out = self.current_output_text
        if out is None:
            return
        out.configure(state="normal")
        out.delete("1.0", "end")
        out.insert("end", "Running...\n")
        out.configure(state="disabled")

        threading.Thread(target=self._execute, args=(tool, kw), daemon=True).start()


    def _pick_folder(self, var):
        path = filedialog.askdirectory()
        if path:
            var.set(path)

    def _pick_file(self, var):
        path = filedialog.askopenfilename(filetypes=[("PNG", "*.png"), ("All", "*.*")])
        if path:
            var.set(path)
    def _execute(self, tool, kw):
        out = self.current_output_text

        old = sys.stdout
        buf = StringIO()
        sys.stdout = buf

        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            mp = os.path.normpath(os.path.join(script_dir, tool["file_path"]))

            if not os.path.exists(mp):
                print(f"Script not found: {mp}")
            else:
                spec = importlib.util.spec_from_file_location("_tool_mod", mp)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                func = getattr(mod, tool["function"])
                r = func(**kw)
                if r is not None:
                    print(f"\nReturned: {r}")
        except Exception as e:
            print(f"Error: {e}")
        finally:
            sys.stdout = old

        output = buf.getvalue()

        def update():
            if out is None:
                return
            out.configure(state="normal")
            out.delete("1.0", "end")
            out.insert("end", output if output else "Done (no output).")
            out.configure(state="disabled")
            out.see("end")

        self.root.after(0, update)


if __name__ == "__main__":
    app = ToolLauncherApp()
    app.root.mainloop()
