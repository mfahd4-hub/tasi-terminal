import yfinance as yf
known = {"4061": 15.02, "1304": 32.2, "6020": 11.5, "1322": 56.05, "4270": 33.5, "6070": 35.8, "2222": None, "1120": None}
print("yfinance", yf.__version__)
for s, c30 in known.items():
    t = yf.Ticker(s + ".SR")
    d = t.history(period="1y", interval="1d")
    print(f"\n== {s} known 30 Dec close {c30}")
    print("daily :", [(str(i.date())[5:], None if r.Close != r.Close else round(r.Close, 3), int(r.Volume) if r.Volume == r.Volume else None) for i, r in d.tail(4).iterrows()])
    for iv in ("1h", "15m"):
        try:
            h = t.history(period="5d", interval=iv)
            g = h["Close"].dropna()
            print(iv, ":", {str(k)[5:]: (round(v.iloc[-1], 3), v.index[-1].strftime("%H:%M")) for k, v in g.groupby(g.index.date)})
        except Exception as e:
            print(iv, "error", e)
    try:
        t2 = yf.Ticker(s + ".SR"); t2.history(period="1d", interval="1d"); m = t2.history_metadata
        print("meta  :", {k: m.get(k) for k in ("regularMarketPrice", "chartPreviousClose", "previousClose")})
    except Exception as e:
        print("meta error", e)
    try:
        f = yf.Ticker(s + ".SR").fast_info
        print("fast  :", round(f.previous_close, 3), round(f.regular_market_previous_close, 3))
    except Exception as e:
        print("fast error", e)
