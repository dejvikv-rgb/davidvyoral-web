import os
import json
from datetime import datetime, timezone
from google import genai
from google.genai import types

def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Chybí GEMINI_API_KEY")

    client = genai.Client(api_key=api_key)
    prompt = """
    Vyhledej aktuální dnešní finanční a burzovní zprávy (USA, Evropa, tech/AI, sazby Fed/ČNB, zlato)
    a vrať POUZE čistý validní JSON (bez markdownu) v této přesné struktuře:
    {
      "updatedAt": "aktuální ISO čas",
      "fxRate": 23.5,
      "news": [
        {
          "title": "Nadpis hlavní události česky",
          "impact": "Pozitivní / Negativní / Neutrální",
          "tickers": ["NVDA", "CSPX"],
          "summary": "Stručné shrnutí situace česky",
          "action": "Co to znamená pro nás & Jak z toho vytěžit (konkrétní krok pro investora)"
        }
      ],
      "radar": [
        {
          "ticker": "NOW",
          "name": "ServiceNow",
          "status": "Příležitost / Férová cena / Pozor na nadhodnocení",
          "note": "Krátké zdůvodnění valuace a zpráv česky"
        }
      ],
      "whales": [
        {
          "investor": "Warren Buffett (Berkshire Hathaway)",
          "topHoldings": ["AAPL", "AXP", "BAC"],
          "recentMove": "Stručný popis posledního 13F kroku česky"
        }
      ],
      "prices": {
        "CSPX": 620.0,
        "NOW": 950.0,
        "NVDA": 140.0,
        "XAU": 2650.0
      }
    }
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[{"google_search": {}}],
            temperature=0.2
        )
    )

    text = response.text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    data = json.loads(text)
    data["updatedAt"] = datetime.now(timezone.utc).isoformat()

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
