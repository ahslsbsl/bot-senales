import os, json, urllib.request, urllib.parse

token = os.environ["TELEGRAM_TOKEN"]
chat_id = os.environ["CHAT_ID"]

def enviar(mensaje):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    datos = urllib.parse.urlencode({"chat_id": chat_id, "text": mensaje}).encode()
    urllib.request.urlopen(url, data=datos)

def ema(valores, periodo):
    k = 2 / (periodo + 1)
    resultado = valores[0]
    for v in valores[1:]:
        resultado = v * k + resultado * (1 - k)
    return resultado

def rsi(valores, periodo=14):
    ganancias, perdidas = [], []
    for i in range(1, len(valores)):
        cambio = valores[i] - valores[i-1]
        ganancias.append(max(cambio, 0))
        perdidas.append(max(-cambio, 0))
    g = sum(ganancias[-periodo:]) / periodo
    p = sum(perdidas[-periodo:]) / periodo
    if p == 0:
        return 100
    return 100 - (100 / (1 + g / p))

url = "https://query1.finance.yahoo.com/v8/finance/chart/EURUSD=X?interval=5m&range=2d"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
datos = json.loads(urllib.request.urlopen(req).read())
cierres = datos["chart"]["result"][0]["indicators"]["quote"][0]["close"]
cierres = [c for c in cierres if c is not None]

precio = cierres[-1]
ema9 = ema(cierres, 9)
ema21 = ema(cierres, 21)
r = rsi(cierres)

puntos = 0
puntos += 2 if ema9 > ema21 else -2
puntos += 1 if precio > ema9 else -1
puntos += 1 if 50 < r < 70 else -1 if 30 < r < 50 else 0

if puntos >= 0:
    senal = "🟢 COMPRA"
else:
    senal = "🔴 VENTA"

fuerza = "FUERTE" if abs(puntos) >= 3 else "NORMAL"

mensaje = f"{senal}\n\nEUR/USD - 5 minutos\nPrecio: {precio:.5f}\nRSI: {r:.1f}\nFuerza: {fuerza}"
enviar(mensaje)
print(mensaje)
