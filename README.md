# 🔷 CyberScrape — Product Intelligence Engine

A premium **Cyberpunk-themed** desktop web scraper built with Python + Tkinter.
Extracts product Name, Price, and Rating from e-commerce websites and exports to CSV.

---

## ✨ Features

| Feature | Detail |
|---|---|
| Premium Cyberpunk UI | Dark `#0D1117` bg · Neon Blue `#00D4FF` & Neon Purple `#BD00FF` accents |
| Multi-page scraping | Follows pagination automatically up to your chosen page limit |
| Live table updates | Products appear in the table as they stream in |
| Sortable columns | Click any column header to sort ascending / descending |
| Filter bar | Instantly filter displayed results by product name |
| CSV export | Saves Name, Price, Rating with a file-save dialog |
| Open CSV | Launch the exported file directly from the app |
| Stat cards | Live counters for Products Found, Pages Scraped, Rows Exported |
| Progress bar | Animated indeterminate bar while scraping runs |
| Stop button | Cancel a long scrape at any time |
| Graceful error handling | Friendly dialogs for network failures, bad URLs, empty results |

---

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/your-username/cyberscrape.git
cd cyberscrape
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```
> Tkinter is part of the Python standard library.  
> On Ubuntu/Debian: `sudo apt install python3-tk`

### 3. Run the app
```bash
python main.py
```

---

## 🎮 How to Use

1. **Enter a URL** — the default is `https://books.toscrape.com/`
2. **Set Max Pages** — controls how many pagination pages to follow (1–50)
3. **Click ▶ Start Scraping** — products stream into the table in real time
4. **Filter** — type in the filter box to narrow down displayed products
5. **Sort** — click a column header to sort by that column
6. **↓ Export CSV** — choose a save location; all products are written to CSV
7. **⊞ Open CSV** — opens the last exported file in your system's default app
8. **✕ Clear Data** — wipes the table and resets counters

---

## 📁 Project Structure

```
cyberscrape/
├── main.py          # Entry point — window setup, icon, launch
├── gui.py           # All Tkinter UI: layout, widgets, event handlers
├── scraper.py       # HTTP fetching, HTML parsing, pagination
├── utils.py         # CSV export, file-open helper, URL validation
├── requirements.txt # Third-party dependencies
└── README.md        # This file
```

---

## 🧠 How the Scraper Works

```
main.py
  └─► ScraperApp (gui.py)
        └─► _scrape_worker() [background thread]
              └─► scrape() generator (scraper.py)
                    ├─► requests.get(page_url)
                    ├─► BeautifulSoup.parse()
                    ├─► _parse_books_page() → list[dict]
                    └─► _get_next_url() → follow pagination
```

- **Thread safety**: scraping runs in a daemon thread; UI updates use `root.after(0, callback)`.
- **Stop event**: a `threading.Event` lets the UI cancel scraping cleanly mid-flight.
- **Generator pattern**: `scrape()` yields one product at a time, so the UI stays responsive regardless of page count.

---

## 🖥 Tested On

- Python 3.11 / 3.12 · Windows 11 / Ubuntu 22.04 / macOS 14
- Target site: **books.toscrape.com** (a legal, public scraping sandbox)

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `requests` | HTTP page fetching |
| `beautifulsoup4` | HTML parsing |
| `tkinter` | Desktop GUI (stdlib) |
| `csv` | Data export (stdlib) |

---

## ⚠️ Disclaimer

This tool is built for educational and portfolio purposes.  
Always review a website's `robots.txt` and Terms of Service before scraping.

---

## 📄 License

MIT — free to use, modify, and distribute.
