"""
main.py — Entry point for CyberScrape Web Scraper.
Run:  python main.py
"""

import tkinter as tk
from gui import ScraperApp


def main():
    root = tk.Tk()
    root.title("CyberScrape — Product Intelligence Engine")

    # Window sizing and centering
    w, h = 1100, 720
    root.minsize(1000, 640)
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x = (sw - w) // 2
    y = (sh - h) // 2
    root.geometry(f"{w}x{h}+{x}+{y}")

    # Taskbar icon (coloured square via PhotoImage — no external image needed)
    icon = tk.PhotoImage(width=32, height=32)
    icon.put("#00D4FF", to=(0, 0, 32, 32))
    icon.put("#BD00FF", to=(0, 0, 16, 16))
    icon.put("#0D1117", to=(4, 4, 12, 12))
    root.iconphoto(True, icon)

    app = ScraperApp(root)  # noqa: F841
    root.mainloop()


if __name__ == "__main__":
    main()
