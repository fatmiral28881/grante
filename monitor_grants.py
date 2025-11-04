import requests, time, sqlite3, hashlib, os
from bs4 import BeautifulSoup
import telegram

TELE_TOKEN = os.getenv("7525833641:AAGYkqtAi3y5aM241P1WiUTAeEEtQHGbQd4")
CHAT_ID = os.getenv("5276766984")

DB = "grants.db"
SOURCE_URL = "https://kiesa.rks-gov.net/Page.aspx?id=2,5,969"

def setup_db():
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS items (hash TEXT PRIMARY KEY)")
    conn.close()

def hash_text(s):
    return hashlib.sha256(s.encode()).hexdigest()

def fetch_posts():
    r = requests.get(SOURCE_URL)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    posts = []
    for a in soup.select("a"):
        title = a.get_text(strip=True)
        link = a.get("href")
        if link and "Page.aspx?id" in link and title:
            if not link.startswith("http"):
                link = "https://kiesa.rks-gov.net/" + link
            posts.append((title, link))
    return posts

def send_new(bot, title, link):
    msg = f"🆕 Grant i ri: {title}\n{link}"
    bot.send_message(chat_id=CHAT_ID, text=msg)

def main():
    setup_db()
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    bot = telegram.Bot(TELE_TOKEN)

    for title, link in fetch_posts():
        h = hash_text(title + link)
        cur.execute("SELECT 1 FROM items WHERE hash=?", (h,))
        if not cur.fetchone():
            send_new(bot, title, link)
            cur.execute("INSERT INTO items(hash) VALUES(?)", (h,))
            conn.commit()

    conn.close()

if __name__ == "__main__":
    main()
