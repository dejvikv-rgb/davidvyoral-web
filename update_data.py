import os
import re
import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
import yfinance as yf

TICKERS = {
    "CSPX": "CSPX.L",
    "NOW": "NOW",
    "NVDA": "NVDA",
    "NVO": "NVO",
    "GOOGL": "GOOGL",
    "MSFT": "MSFT",
    "AMZN": "AMZN",
    "UBER": "UBER",
    "PLTR": "PLTR",
    "TSLA": "TSLA",
    "XAU": "GC=F"
}

def get_fx_rate():
    try:
        hist = yf.Ticker("CZK=X").history(period="2d")
        if not hist.empty:
            return round(float(hist["Close"].iloc[-1]), 2)
    except Exception:
        pass
    return 23.5

def get_prices():
    prices = {}
    for label, symbol in TICKERS.items():
        try:
            hist = yf.Ticker(symbol).history(period="2d")
            if not hist.empty:
                prices[label] = round(float(hist["Close"].iloc[-1]), 2)
        except Exception:
            continue
    return prices

def get_rss_news():
    url = "https://feeds.finance.yahoo.com/rss/2.0/headline?s=NVDA,NOW,MSFT,GOOGL,SPY&region=US&lang=en-US"
    items = []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            root = ET.fromstring(resp.read())
        for item in root.findall("./channel/item")[:6]:
            title = (item.findtext("title") or "").strip()
            desc = (item.findtext("description") or "").strip()
            items.append({
                "title": title,
                "impact": "Neutrální",
                "tickers": ["CSPX", "NVDA", "NOW"],
                "summary": desc[:220] if desc else title,
                "action": "Sleduj reakci trhu a drž se maximální váhy pozice v kalkulačce rizika."
            })
    except Exception:
        pass
    return items

def enrich_with_gemini(news_list, prices, fx_rate):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key or not news_list:
        return None
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        headlines = "\n".join(f"- {n['title']}" for n in news_list)
        prompt = (
            f"Kurz USD/CZK je {fx_rate}, ceny: {json.dumps(prices)}. "
            f"Preloz a analyzuj tyto burzovni titulky do cestiny:\n{headlines}\n\n"
            "Vrat POUZE validni JSON objekt bez markdownu v teto strukture: "
            '{"news": [{"title": "Cesky nadpis", "impact": "Pozitivni / Negativni / Neutralni", '
            '"tickers": ["NVDA"], "summary": "Strucne shrnuti cesky", '
            '"action": "Co to znamena pro nas & Jak z toho vytezit"}]}'
        )
        for model_name in ("gemini-3.8-flash-lite", "gemini-3.8-flash"):
            try:
                resp = client.models.generate_content(model=model_name, contents=prompt)
                raw = (resp.text or "").strip()
                m = re.search(r"\{.*\}", raw, re.DOTALL)
                if m:
                    parsed = json.loads(m.group(0))
                    if parsed.get("news"):
                        return parsed["news"]
            except Exception:
                continue
    except Exception:
        pass
    return None

def main():
    fx_rate = get_fx_rate()
    prices = get_prices()
    news = get_rss_news()

    ai_news = enrich_with_gemini(news, prices, fx_rate)
    if ai_news:
        news = ai_news

    data = {
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "fxRate": fx_rate,
        "prices": prices,
        "news": news,
        "radar": [
            {"ticker": "NOW", "name": "ServiceNow", "status": "Příležitost", "note": f"Aktuální cena {prices.get('NOW', 'N/A')} USD — silný enterprise AI software."},
            {"ticker": "CSPX", "name": "iShares Core S&P 500", "status": "Férová cena", "note": f"Aktuální cena {prices.get('CSPX', 'N/A')} USD — jádro dlouhodobého DCA portfolia."},
            {"ticker": "NVDA", "name": "NVIDIA", "status": "Růstový lídr", "note": f"Aktuální cena {prices.get('NVDA', 'N/A')} USD — sledovat marže a capex hyperscalerů."},
            {"ticker": "PLTR", "name": "Palantir", "status": "Pozor na nadhodnocení", "note": f"Aktuální cena {prices.get('PLTR', 'N/A')} USD — vysoký valuační násobek, hlídat velikost pozice."}
        ],
        "whales": [
            {"investor": "Warren Buffett (Berkshire Hathaway)", "topHoldings": ["AAPL", "AXP", "BAC", "KO"], "recentMove": "Drží rekordní hotovost v pokladničních poukázkách (13F report s 45denním zpožděním)."},
            {"investor": "Bill Ackman (Pershing Square)", "topHoldings": ["UBER", "BN", "GOOGL", "AMZN"], "recentMove": "Koncentrované portfolio 10–12 kvalitních firem s vysokým volným cash flow."},
            {"investor": "Stanley Druckenmiller (Duquesne)", "topHoldings": ["NTRA", "COHR", "TEVA"], "recentMove": "Aktivní rotace do AI infrastruktury a biotechnologií."}
        ]
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"OK: data.json vygenerovan (FX={fx_rate}, ceny={len(prices)}, zpravy={len(news)})")

if __name__ == "__main__":
    main()
