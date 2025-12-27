import aiohttp
import asyncio
import random
from bs4 import BeautifulSoup

# -------------------------------------
# CONFIGURATION PRINCIPALE
# -------------------------------------
WEBHOOK_URL = "https://discord.com/api/webhooks/1454578953476898826/H97XC5PTRpfEs0g4-Ou3x-ILzOhuq9DvF1bW33OfxVK2bL9gcWNPqAF6jzVkmtOqwoa1"

VINTED_URL = "https://www.vinted.co.uk/catalog?search_text=Nike%20phenom%20elite&search_id=29725311322&size_ids[]=207&size_ids[]=208&size_ids[]=209&size_ids[]=210&page=1&time=1766770868&brand_ids[]=53&status_ids[]=6&status_ids[]=1&status_ids[]=2&status_ids[]=3&price_to=40&currency=GBP"

INTERVAL_MIN = 600   # 10 minutes
INTERVAL_MAX = 750   # 12,5 minutes

seen_items = set()

# -------------------------------------
# EXTRACTION DES DONNÉES VINTED
# -------------------------------------
async def fetch_html(session, url):
    headers = {"User-Agent": "Mozilla/5.0"}
    async with session.get(url, headers=headers) as response:
        return await response.text()

def parse_vinted(html):
    soup = BeautifulSoup(html, "html.parser")
    items = []

    for card in soup.select("div.feed-grid__item"):
        title_elem = card.select_one("div.catalog-item-title")
        if not title_elem:
            continue

        title = title_elem.text.strip()
        link_elem = card.find("a", href=True)
        link = "https://www.vinted.co.uk" + link_elem["href"] if link_elem else "N/A"

        size_elem = card.select_one("div.catalog-item-size")
        size = size_elem.text.strip() if size_elem else "N/A"

        condition_elem = card.select_one("div.catalog-item-condition")
        condition = condition_elem.text.strip() if condition_elem else "N/A"

        price_elem = card.select_one("span.price.price-main")
        price = price_elem.text.strip() if price_elem else "N/A"

        seller_elem = card.select_one("div.user-rating-stars")
        seller_stars = seller_elem.text.strip() if seller_elem else "N/A"

        items.append({
            "title": title,
            "link": link,
            "size": size,
            "condition": condition,
            "price": price,
            "stars": seller_stars
        })
    return items

# -------------------------------------
# ENVOI DU MESSAGE SUR DISCORD
# -------------------------------------
async def send_to_discord(item):
    content = (
        f"**Nouvelle annonce trouvée sur Vinted UK !** 🇬🇧\n"
        f"**Titre :** {item['title']}\n"
        f"**Prix :** {item['price']}\n"
        f"**Taille :** {item['size']}\n"
        f"**État :** {item['condition']}\n"
        f"**⭐ Vendeur :** {item['stars']}\n"
        f"🔗 {item['link']}"
    )
    async with aiohttp.ClientSession() as session:
        await session.post(WEBHOOK_URL, json={"content": content})

# -------------------------------------
# SURVEILLANCE CONTINUE
# -------------------------------------
async def monitor_vinted():
    print("🚀 Bot Vinted UK lancé (surveillance continue)")
    async with aiohttp.ClientSession() as session:
        while True:
            try:
                html = await fetch_html(session, VINTED_URL)
                items = parse_vinted(html)

                for item in items:
                    if item["link"] not in seen_items:
                        seen_items.add(item["link"])
                        await send_to_discord(item)

                wait_time = random.randint(INTERVAL_MIN, INTERVAL_MAX)
                print(f"⏳ Attente de {wait_time} secondes avant la prochaine vérification...")
                await asyncio.sleep(wait_time)

            except Exception as e:
                print("⚠️ Erreur :", e)
                await asyncio.sleep(60)

# -------------------------------------
# LANCEMENT DU BOT
# -------------------------------------
if __name__ == "__main__":
    asyncio.run(monitor_vinted())
