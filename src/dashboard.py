from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import FancyBboxPatch, Rectangle
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
df = pd.read_csv(KOK / "data" / "veri.csv", index_col="tarih", parse_dates=True)

ARKA, KART, YAZI, SOLUK, CIZGI = "#0f1117", "#1a1d27", "#ffffff", "#a3a8b8", "#2c3040"
RENK = {"Gram altın": "#c98500", "BIST100": "#199e70", "Mevduat": "#9085e9", "Dolar": "#3987e5"}

# Hesaplar (analiz.py ile aynı)
nominal = pd.DataFrame(index=df.index)
for kolon, ad in [("gram_altin", "Gram altın"), ("bist100", "BIST100"), ("dolar", "Dolar")]:
    nominal[ad] = 100 * df[kolon] / df[kolon].iloc[0]
aylik_faiz = df["mevduat_faizi"].shift(1) / 100 / 12 * (1 - 0.15)
nominal["Mevduat"] = 100 * (1 + aylik_faiz.fillna(0)).cumprod()
enflasyon = df["tufe"] / df["tufe"].iloc[0]
reel = nominal.div(enflasyon, axis=0)
sira = reel.iloc[-1].sort_values(ascending=False).index

plt.rcParams.update({"font.family": "Segoe UI", "text.color": YAZI})
fig = plt.figure(figsize=(10.8, 13.5), facecolor=ARKA)

# Başlık
fig.text(0.06, 0.955, "Hangi yatırım enflasyonu yendi?", fontsize=31, fontweight="bold")
fig.text(0.06, 0.927, "Kasım 2021'de yatırılan 100 TL'nin Kasım 2026'daki alım gücü",
         fontsize=15, color=SOLUK)
fig.text(0.06, 0.903, f"Aynı dönemde fiyatlar yaklaşık {enflasyon.iloc[-1]:.1f}".replace(".", ",")
         + " katına çıktı (TÜFE)", fontsize=13, color=SOLUK)

# Kartlar
GEN, BOS = 0.205, 0.02
for i, ad in enumerate(sira):
    x = 0.06 + i * (GEN + BOS)
    deger = reel[ad].iloc[-1]
    fig.add_artist(FancyBboxPatch((x, 0.745), GEN, 0.135, transform=fig.transFigure,
                   boxstyle="round,pad=0,rounding_size=0.012", facecolor=KART, edgecolor="none"))
    fig.add_artist(Rectangle((x + 0.018, 0.855), 0.04, 0.005, transform=fig.transFigure,
                   color=RENK[ad]))
    fig.text(x + 0.018, 0.829, ad, fontsize=14, color=SOLUK)
    fig.text(x + 0.018, 0.787, f"{deger:.0f} TL", fontsize=29, fontweight="bold")
    isaret = "▲" if deger >= 100 else "▼"
    fig.text(x + 0.018, 0.761, f"{isaret} %{abs(deger - 100):.0f} reel", fontsize=13,
             color="#3ecf8e" if deger >= 100 else "#ff6b6b")


def sadelestir(ax):
    ax.set_facecolor(ARKA)
    for kenar in ax.spines.values():
        kenar.set_visible(False)
    ax.tick_params(colors=SOLUK, labelsize=12, length=0)


# Çizgi grafik
fig.text(0.06, 0.708, "Zaman içinde reel değer (başlangıç = 100)", fontsize=17, fontweight="bold")
ax = fig.add_axes([0.09, 0.385, 0.85, 0.28])
sadelestir(ax)
for ad in sira:
    ax.plot(reel.index, reel[ad], color=RENK[ad], linewidth=2.6, label=ad)
    ax.plot(reel.index[-1], reel[ad].iloc[-1], "o", color=RENK[ad], markersize=7)
ax.axhline(100, color=SOLUK, linestyle="--", linewidth=1)
ax.grid(axis="y", color=CIZGI, linewidth=0.8)
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncol=4, frameon=False,
          fontsize=12, labelcolor=YAZI)

# Çubuk grafik
fig.text(0.06, 0.325, "Nominal olarak herkes kazandı gibi görünüyor", fontsize=17,
         fontweight="bold")
fig.text(0.06, 0.302, "100 TL'nin dönem sonundaki nominal tutarı  |  kesikli çizgi: enflasyonu yakalamak için gereken",
         fontsize=12, color=SOLUK)
ax2 = fig.add_axes([0.19, 0.095, 0.72, 0.19])
sadelestir(ax2)
son = nominal.iloc[-1][sira]
esik = 100 * enflasyon.iloc[-1]
ax2.barh(list(sira), son.values, color=[RENK[a] for a in sira], height=0.6)
ax2.invert_yaxis()
ax2.axvline(esik, color=YAZI, linestyle="--", linewidth=1.5)
ax2.set_xlim(0, max(son.max(), esik) * 1.15)
ax2.set_xticks([])
for i, v in enumerate(son.values):
    ax2.text(v + 8, i, f"{v:.0f} TL", va="center", fontsize=13, color=YAZI,
             bbox=dict(facecolor=ARKA, edgecolor="none", pad=2), zorder=5)
ax2.text(esik, 3.65, f"{esik:.0f} TL", ha="center", va="top", fontsize=12, color=YAZI)

# Alt bilgi
fig.text(0.06, 0.037, "Kaynak: TCMB EVDS, Yahoo Finance. Temettü, komisyon ve makas hariç; mevduat stopajı %15 varsayıldı.",
         fontsize=11, color=SOLUK)
fig.text(0.06, 0.018, "Yatırım tavsiyesi değildir.", fontsize=11, color=SOLUK)

(KOK / "charts").mkdir(exist_ok=True)
fig.savefig(KOK / "charts" / "dashboard.png", dpi=200, facecolor=ARKA)
print("Hazır:", KOK / "charts" / "dashboard.png")
