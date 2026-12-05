from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
df = pd.read_csv(KOK / "data" / "veri.csv", index_col="tarih", parse_dates=True)

STOPAJ = 0.15  # basitleştirme: gerçek oran dönem içinde değişti

nominal = pd.DataFrame(index=df.index)
for kolon, ad in [("dolar", "Dolar"), ("gram_altin", "Gram altın"), ("bist100", "BIST100")]:
    nominal[ad] = 100 * df[kolon] / df[kolon].iloc[0]

aylik_faiz = df["mevduat_faizi"].shift(1) / 100 / 12 * (1 - STOPAJ)
nominal["Mevduat"] = 100 * (1 + aylik_faiz.fillna(0)).cumprod()

reel = nominal.div(df["tufe"] / df["tufe"].iloc[0], axis=0)

ozet = pd.DataFrame({
    "Nominal (100 TL)": nominal.iloc[-1],
    "Reel (100 TL)": reel.iloc[-1],
    "Oynaklık %": reel.pct_change().std() * 12**0.5 * 100,
    "En büyük düşüş %": (reel / reel.cummax() - 1).min() * 100,
}).round(1).sort_values("Reel (100 TL)", ascending=False)
print(ozet.to_string())
ozet.to_csv(KOK / "data" / "ozet.csv", encoding="utf-8-sig")

ax = reel.plot(figsize=(10, 6), linewidth=2)
ax.axhline(100, color="black", linestyle="--", linewidth=1)
ax.set_title("100 TL'nin reel değeri (Kasım 2021 - Kasım 2026)")
ax.set_ylabel("Alım gücü (başlangıç = 100)")
ax.set_xlabel("")
plt.tight_layout()
plt.savefig(KOK / "charts" / "reel_getiri.png", dpi=200)
plt.show()
