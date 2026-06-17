"""
gui.py — Premium Cyberpunk Theme GUI for the Web Scraper.

Palette:
  BG_VOID      #0D1117  — deepest background
  BG_PANEL     #161B22  — card / panel surfaces
  BG_CARD      #1C2333  — elevated card
  NEON_BLUE    #00D4FF  — primary accent
  NEON_PURPLE  #BD00FF  — secondary accent
  NEON_PINK    #FF2079  — warning / error highlight
  TEXT_PRIMARY #E6EDF3  — body text
  TEXT_DIM     #8B949E  — muted / meta text
  BORDER       #30363D  — panel borders
"""

import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from scraper import scrape
from utils import default_csv_path, export_csv, open_file, validate_url

# ── Colour tokens ─────────────────────────────────────────────────────────────
BG_VOID      = "#0D1117"
BG_PANEL     = "#161B22"
BG_CARD      = "#1C2333"
NEON_BLUE    = "#00D4FF"
NEON_PURPLE  = "#BD00FF"
NEON_PINK    = "#FF2079"
TEXT_PRIMARY = "#E6EDF3"
TEXT_DIM     = "#8B949E"
BORDER       = "#30363D"
ROW_ALT      = "#182030"

# ── Typography ────────────────────────────────────────────────────────────────
FONT_TITLE   = ("Consolas", 22, "bold")
FONT_SUB     = ("Consolas", 10)
FONT_LABEL   = ("Segoe UI", 10, "bold")
FONT_INPUT   = ("Consolas", 11)
FONT_BTN     = ("Segoe UI", 10, "bold")
FONT_STAT    = ("Consolas", 13, "bold")
FONT_TABLE   = ("Segoe UI", 10)
FONT_HEAD    = ("Segoe UI", 10, "bold")
FONT_STATUS  = ("Consolas", 9)


class CyberpunkButton(tk.Frame):
    """A flat button with a neon left-border and hover glow effect."""

    def __init__(self, parent, text, command, accent=NEON_BLUE,
                 width=18, **kwargs):
        super().__init__(parent, bg=BG_PANEL, **kwargs)
        self._accent = accent
        self._command = command

        self._bar = tk.Frame(self, bg=accent, width=3)
        self._bar.pack(side=tk.LEFT, fill=tk.Y)

        self._label = tk.Label(
            self, text=text, font=FONT_BTN,
            bg=BG_PANEL, fg=TEXT_PRIMARY,
            padx=14, pady=10, cursor="hand2",
            width=width, anchor="w"
        )
        self._label.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        for widget in (self, self._label):
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)
            widget.bind("<Button-1>", self._on_click)
        self._bar.bind("<Button-1>", self._on_click)

    def _on_enter(self, _event=None):
        self._label.configure(bg=BG_CARD, fg=self._accent)
        self.configure(bg=BG_CARD)

    def _on_leave(self, _event=None):
        self._label.configure(bg=BG_PANEL, fg=TEXT_PRIMARY)
        self.configure(bg=BG_PANEL)

    def _on_click(self, _event=None):
        if self._command:
            self._command()

    def set_state(self, state: str):
        """Enable / disable the button ('normal' or 'disabled')."""
        color = TEXT_DIM if state == "disabled" else TEXT_PRIMARY
        self._label.configure(fg=color, cursor="arrow" if state == "disabled" else "hand2")
        self._command_backup = self._command
        if state == "disabled":
            for w in (self, self._label, self._bar):
                w.unbind("<Button-1>")
        else:
            for w in (self, self._label, self._bar):
                w.bind("<Button-1>", self._on_click)


class StatCard(tk.Frame):
    """A small metric card with a neon-accented value."""

    def __init__(self, parent, label: str, accent=NEON_BLUE, **kwargs):
        super().__init__(parent, bg=BG_CARD, padx=18, pady=12,
                         highlightbackground=accent,
                         highlightthickness=1, **kwargs)
        tk.Label(self, text=label, font=FONT_SUB,
                 bg=BG_CARD, fg=TEXT_DIM).pack(anchor="w")
        self._value_var = tk.StringVar(value="0")
        tk.Label(self, textvariable=self._value_var, font=FONT_STAT,
                 bg=BG_CARD, fg=accent).pack(anchor="w", pady=(2, 0))

    def set(self, value):
        self._value_var.set(str(value))


class ScraperApp:
    DEFAULT_URL = "https://books.toscrape.com/"

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("CyberScrape — Product Intelligence")
        self.root.configure(bg=BG_VOID)
        self.root.minsize(1000, 680)

        self._products: list[dict] = []
        self._last_csv: str | None = None
        self._stop_event = threading.Event()
        self._scrape_thread: threading.Thread | None = None

        self._build_ui()

    # ── UI Construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()
        self._build_body()
        self._build_status_bar()

    def _build_header(self):
        header = tk.Frame(self.root, bg=BG_PANEL, pady=0)
        header.pack(fill=tk.X)

        # Top neon line
        tk.Frame(header, bg=NEON_BLUE, height=2).pack(fill=tk.X)

        inner = tk.Frame(header, bg=BG_PANEL, padx=30, pady=16)
        inner.pack(fill=tk.X)

        # Title block
        title_col = tk.Frame(inner, bg=BG_PANEL)
        title_col.pack(side=tk.LEFT)

        title_line = tk.Frame(title_col, bg=BG_PANEL)
        title_line.pack(anchor="w")
        tk.Label(title_line, text="CYBER", font=FONT_TITLE,
                 bg=BG_PANEL, fg=NEON_BLUE).pack(side=tk.LEFT)
        tk.Label(title_line, text="SCRAPE", font=FONT_TITLE,
                 bg=BG_PANEL, fg=NEON_PURPLE).pack(side=tk.LEFT)

        tk.Label(title_col,
                 text="Product Intelligence Engine  ·  v1.0",
                 font=FONT_SUB, bg=BG_PANEL, fg=TEXT_DIM).pack(anchor="w")

        # Stat cards (right side)
        cards_frame = tk.Frame(inner, bg=BG_PANEL)
        cards_frame.pack(side=tk.RIGHT)

        self._card_total  = StatCard(cards_frame, "PRODUCTS FOUND", NEON_BLUE)
        self._card_total.pack(side=tk.LEFT, padx=(0, 10))

        self._card_pages  = StatCard(cards_frame, "PAGES SCRAPED", NEON_PURPLE)
        self._card_pages.pack(side=tk.LEFT, padx=(0, 10))

        self._card_export = StatCard(cards_frame, "ROWS EXPORTED", "#00FF9F")
        self._card_export.pack(side=tk.LEFT)

        # Bottom accent line (purple)
        tk.Frame(header, bg=NEON_PURPLE, height=1).pack(fill=tk.X)

    def _build_body(self):
        body = tk.Frame(self.root, bg=BG_VOID)
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=16)

        # Left sidebar
        sidebar = tk.Frame(body, bg=BG_VOID, width=230)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 16))
        sidebar.pack_propagate(False)
        self._build_sidebar(sidebar)

        # Right main area
        main = tk.Frame(body, bg=BG_VOID)
        main.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_main_panel(main)

    def _build_sidebar(self, parent):
        # URL panel
        url_card = tk.Frame(parent, bg=BG_PANEL,
                            highlightbackground=BORDER, highlightthickness=1)
        url_card.pack(fill=tk.X, pady=(0, 14))

        tk.Frame(url_card, bg=NEON_BLUE, height=2).pack(fill=tk.X)

        url_inner = tk.Frame(url_card, bg=BG_PANEL, padx=14, pady=14)
        url_inner.pack(fill=tk.X)

        tk.Label(url_inner, text="TARGET URL", font=FONT_LABEL,
                 bg=BG_PANEL, fg=NEON_BLUE).pack(anchor="w")

        self._url_var = tk.StringVar(value=self.DEFAULT_URL)
        url_entry = tk.Entry(
            url_inner, textvariable=self._url_var,
            font=FONT_INPUT, bg=BG_CARD, fg=TEXT_PRIMARY,
            insertbackground=NEON_BLUE, relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=NEON_BLUE
        )
        url_entry.pack(fill=tk.X, pady=(6, 0))

        # Pages limit
        limit_row = tk.Frame(url_inner, bg=BG_PANEL)
        limit_row.pack(fill=tk.X, pady=(10, 0))
        tk.Label(limit_row, text="MAX PAGES", font=FONT_LABEL,
                 bg=BG_PANEL, fg=NEON_PURPLE).pack(side=tk.LEFT)
        self._pages_var = tk.StringVar(value="5")
        tk.Spinbox(
            limit_row, from_=1, to=50,
            textvariable=self._pages_var, width=5,
            font=FONT_INPUT, bg=BG_CARD, fg=NEON_PURPLE,
            buttonbackground=BG_CARD, relief=tk.FLAT,
            insertbackground=NEON_PURPLE
        ).pack(side=tk.RIGHT)

        # ── Action buttons ────────────────────────────────────────────────────
        actions_card = tk.Frame(parent, bg=BG_PANEL,
                                highlightbackground=BORDER, highlightthickness=1)
        actions_card.pack(fill=tk.X, pady=(0, 14))

        tk.Frame(actions_card, bg=NEON_PURPLE, height=2).pack(fill=tk.X)
        actions_inner = tk.Frame(actions_card, bg=BG_PANEL, padx=8, pady=12)
        actions_inner.pack(fill=tk.X)

        tk.Label(actions_inner, text="ACTIONS", font=FONT_LABEL,
                 bg=BG_PANEL, fg=TEXT_DIM).pack(anchor="w", padx=6, pady=(0, 8))

        self._btn_scrape = CyberpunkButton(
            actions_inner, "▶  Start Scraping", self._start_scrape,
            accent=NEON_BLUE, width=20
        )
        self._btn_scrape.pack(fill=tk.X, pady=2)

        self._btn_stop = CyberpunkButton(
            actions_inner, "■  Stop", self._stop_scrape,
            accent=NEON_PINK, width=20
        )
        self._btn_stop.pack(fill=tk.X, pady=2)
        self._btn_stop.set_state("disabled")

        tk.Frame(actions_inner, bg=BORDER, height=1).pack(fill=tk.X, pady=8)

        self._btn_export = CyberpunkButton(
            actions_inner, "↓  Export CSV", self._export_csv,
            accent="#00FF9F", width=20
        )
        self._btn_export.pack(fill=tk.X, pady=2)

        self._btn_open = CyberpunkButton(
            actions_inner, "⊞  Open CSV", self._open_csv,
            accent=NEON_PURPLE, width=20
        )
        self._btn_open.pack(fill=tk.X, pady=2)

        self._btn_clear = CyberpunkButton(
            actions_inner, "✕  Clear Data", self._clear_data,
            accent=TEXT_DIM, width=20
        )
        self._btn_clear.pack(fill=tk.X, pady=2)

        # Progress bar card
        prog_card = tk.Frame(parent, bg=BG_PANEL,
                             highlightbackground=BORDER, highlightthickness=1)
        prog_card.pack(fill=tk.X)

        tk.Frame(prog_card, bg="#00FF9F", height=2).pack(fill=tk.X)
        prog_inner = tk.Frame(prog_card, bg=BG_PANEL, padx=14, pady=12)
        prog_inner.pack(fill=tk.X)

        tk.Label(prog_inner, text="PROGRESS", font=FONT_LABEL,
                 bg=BG_PANEL, fg=TEXT_DIM).pack(anchor="w")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Cyber.Horizontal.TProgressbar",
            troughcolor=BG_CARD,
            background=NEON_BLUE,
            darkcolor=NEON_BLUE,
            lightcolor=NEON_BLUE,
            bordercolor=BG_PANEL,
            thickness=8
        )
        self._progress = ttk.Progressbar(
            prog_inner, mode="indeterminate",
            style="Cyber.Horizontal.TProgressbar"
        )
        self._progress.pack(fill=tk.X, pady=(8, 0))

        self._prog_label = tk.Label(
            prog_inner, text="Idle", font=FONT_STATUS,
            bg=BG_PANEL, fg=TEXT_DIM, wraplength=200, justify=tk.LEFT
        )
        self._prog_label.pack(anchor="w", pady=(4, 0))

    def _build_main_panel(self, parent):
        # Table card
        table_card = tk.Frame(parent, bg=BG_PANEL,
                              highlightbackground=BORDER, highlightthickness=1)
        table_card.pack(fill=tk.BOTH, expand=True)

        tk.Frame(table_card, bg=NEON_BLUE, height=2).pack(fill=tk.X)

        header_row = tk.Frame(table_card, bg=BG_PANEL, padx=16, pady=10)
        header_row.pack(fill=tk.X)

        tk.Label(header_row, text="EXTRACTED PRODUCTS",
                 font=FONT_LABEL, bg=BG_PANEL, fg=NEON_BLUE).pack(side=tk.LEFT)

        self._filter_var = tk.StringVar()
        self._filter_var.trace_add("write", lambda *_: self._apply_filter())
        filter_entry = tk.Entry(
            header_row, textvariable=self._filter_var,
            font=FONT_INPUT, bg=BG_CARD, fg=TEXT_PRIMARY,
            insertbackground=NEON_BLUE, relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=NEON_BLUE,
            width=24
        )
        filter_entry.pack(side=tk.RIGHT)
        tk.Label(header_row, text="FILTER:", font=FONT_LABEL,
                 bg=BG_PANEL, fg=TEXT_DIM).pack(side=tk.RIGHT, padx=(0, 6))

        # Treeview
        style = ttk.Style()
        style.configure(
            "Cyber.Treeview",
            background=BG_VOID,
            foreground=TEXT_PRIMARY,
            fieldbackground=BG_VOID,
            rowheight=30,
            font=FONT_TABLE,
            borderwidth=0
        )
        style.configure(
            "Cyber.Treeview.Heading",
            background=BG_CARD,
            foreground=NEON_BLUE,
            font=FONT_HEAD,
            relief=tk.FLAT,
            borderwidth=0
        )
        style.map(
            "Cyber.Treeview",
            background=[("selected", BG_CARD)],
            foreground=[("selected", NEON_BLUE)]
        )
        style.map(
            "Cyber.Treeview.Heading",
            background=[("active", BG_CARD)]
        )

        tree_frame = tk.Frame(table_card, bg=BG_VOID)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        columns = ("#", "Name", "Price", "Rating")
        self._tree = ttk.Treeview(
            tree_frame, columns=columns, show="headings",
            style="Cyber.Treeview", selectmode="browse"
        )

        col_widths = {"#": 50, "Name": 500, "Price": 120, "Rating": 110}
        col_anchors = {"#": "center", "Name": "w", "Price": "center", "Rating": "center"}
        for col in columns:
            self._tree.heading(col, text=col,
                               command=lambda c=col: self._sort_by(c))
            self._tree.column(col, width=col_widths[col],
                              anchor=col_anchors[col], minwidth=40)

        # Scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient="vertical",
                            command=self._tree.yview)
        self._tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self._tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Alternating row tags
        self._tree.tag_configure("even", background=BG_VOID)
        self._tree.tag_configure("odd",  background=ROW_ALT)
        self._tree.tag_configure("highlight", foreground=NEON_PURPLE)

    def _build_status_bar(self):
        bar = tk.Frame(self.root, bg=BG_PANEL, pady=5)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        tk.Frame(bar, bg=BORDER, height=1).pack(fill=tk.X)

        inner = tk.Frame(bar, bg=BG_PANEL, padx=16)
        inner.pack(fill=tk.X)

        self._status_var = tk.StringVar(
            value="Ready  ·  Enter a URL and press Start Scraping"
        )
        tk.Label(inner, textvariable=self._status_var, font=FONT_STATUS,
                 bg=BG_PANEL, fg=TEXT_DIM, anchor="w").pack(side=tk.LEFT)

        tk.Label(inner, text="books.toscrape.com  ·  CyberScrape v1.0",
                 font=FONT_STATUS, bg=BG_PANEL, fg=TEXT_DIM).pack(side=tk.RIGHT)

    # ── Scraping ──────────────────────────────────────────────────────────────

    def _start_scrape(self):
        try:
            url = validate_url(self._url_var.get())
        except ValueError as e:
            messagebox.showerror("Invalid URL", str(e))
            return

        try:
            max_pages = int(self._pages_var.get())
        except ValueError:
            max_pages = 5

        self._url_var.set(url)
        self._products.clear()
        self._refresh_table()
        self._card_total.set(0)
        self._card_pages.set(0)

        self._stop_event.clear()
        self._btn_scrape.set_state("disabled")
        self._btn_stop.set_state("normal")
        self._progress.start(12)
        self._set_status("Connecting…")

        self._scrape_thread = threading.Thread(
            target=self._scrape_worker,
            args=(url, max_pages),
            daemon=True
        )
        self._scrape_thread.start()

    def _scrape_worker(self, url: str, max_pages: int):
        pages_seen = set()
        page_count = 0

        def on_progress(msg: str):
            self.root.after(0, self._set_status, msg)

            # Track page count
            nonlocal page_count
            if "page" in msg.lower():
                import re
                m = re.search(r"page (\d+)", msg, re.IGNORECASE)
                if m:
                    p = int(m.group(1))
                    if p not in pages_seen:
                        pages_seen.add(p)
                        page_count = len(pages_seen)
                        self.root.after(0, self._card_pages.set, page_count)

            if page_count >= max_pages:
                self._stop_event.set()

        try:
            for product in scrape(url, on_progress, self._stop_event):
                if self._stop_event.is_set():
                    break
                self._products.append(product)
                self.root.after(0, self._on_product_received)
        except ConnectionError as exc:
            self.root.after(0, messagebox.showerror, "Network Error", str(exc))
        except Exception as exc:  # noqa: BLE001
            self.root.after(0, messagebox.showerror, "Unexpected Error", str(exc))
        finally:
            self.root.after(0, self._scrape_done)

    def _on_product_received(self):
        count = len(self._products)
        self._card_total.set(count)
        # Add only the newest row
        p = self._products[-1]
        tag = "odd" if count % 2 else "even"
        self._tree.insert("", tk.END, values=(count, p["Name"], p["Price"], p["Rating"]), tags=(tag,))
        self._tree.yview_moveto(1.0)

    def _scrape_done(self):
        self._progress.stop()
        self._btn_scrape.set_state("normal")
        self._btn_stop.set_state("disabled")
        count = len(self._products)
        if count:
            self._set_status(f"✔  Done — {count} products extracted. Ready to export.")
        else:
            self._set_status("No products found. Check the URL or site structure.")

    def _stop_scrape(self):
        self._stop_event.set()
        self._set_status("Stopping…")

    # ── Table Helpers ─────────────────────────────────────────────────────────

    def _refresh_table(self):
        for row in self._tree.get_children():
            self._tree.delete(row)

    def _apply_filter(self):
        query = self._filter_var.get().lower().strip()
        self._refresh_table()
        source = self._products
        i = 0
        for p in source:
            if query and query not in p["Name"].lower():
                continue
            i += 1
            tag = "odd" if i % 2 else "even"
            self._tree.insert("", tk.END,
                              values=(i, p["Name"], p["Price"], p["Rating"]),
                              tags=(tag,))

    _sort_reverse: dict = {}

    def _sort_by(self, col: str):
        items = [(self._tree.set(k, col), k) for k in self._tree.get_children("")]
        rev = self._sort_reverse.get(col, False)
        try:
            items.sort(key=lambda t: float(t[0].replace("£", "").replace("★", "").strip()), reverse=rev)
        except ValueError:
            items.sort(key=lambda t: t[0].lower(), reverse=rev)
        for idx, (_, k) in enumerate(items):
            self._tree.move(k, "", idx)
            tag = "odd" if idx % 2 else "even"
            self._tree.item(k, tags=(tag,))
        self._sort_reverse[col] = not rev

    # ── Actions ───────────────────────────────────────────────────────────────

    def _export_csv(self):
        if not self._products:
            messagebox.showwarning("Nothing to Export", "Scrape some products first.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=f"products_{len(self._products)}.csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Save scraped products as CSV"
        )
        if not path:
            return
        try:
            count = export_csv(self._products, path)
            self._last_csv = path
            self._card_export.set(count)
            self._set_status(f"✔  Exported {count} rows → {path}")
            messagebox.showinfo("Export Complete",
                                f"Saved {count} products to:\n{path}")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Export Failed", str(exc))

    def _open_csv(self):
        if not self._last_csv:
            messagebox.showinfo("No CSV", "Export a CSV first, then open it here.")
            return
        try:
            open_file(self._last_csv)
        except OSError as exc:
            messagebox.showerror("Cannot Open File", str(exc))

    def _clear_data(self):
        if self._products and not messagebox.askyesno(
            "Clear Data", f"Delete all {len(self._products)} extracted products?"
        ):
            return
        self._products.clear()
        self._refresh_table()
        self._card_total.set(0)
        self._card_pages.set(0)
        self._card_export.set(0)
        self._last_csv = None
        self._set_status("Data cleared. Ready for a new scrape.")

    def _set_status(self, msg: str):
        self._status_var.set(msg)
        self._prog_label.configure(text=msg)
