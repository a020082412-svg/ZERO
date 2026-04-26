import requests
import numpy as np

class ZeroSystem:

    def analizar_albion(self, item):

        url = f"https://www.albion-online-data.com/api/v2/stats/prices/{item}"
        data = requests.get(url).json()

        precios = [d["sell_price_min"] for d in data if d["sell_price_min"] > 0]

        if len(precios) < 5:
            return {"error": "pocos datos"}

        actual = precios[-1]
        promedio = np.mean(precios)

        if actual < promedio * 0.9:
            decision = "🟢 COMPRAR"
        elif actual > promedio * 1.1:
            decision = "🔴 VENDER"
        else:
            decision = "⏸️ ESPERAR"

        return {
            "item": item,
            "precio": actual,
            "promedio": promedio,
            "decision": decision
        }