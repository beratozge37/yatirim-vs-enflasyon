import os
import shutil
from pathlib import Path
import certifi

# Sertifikayı Türkçe karakter içermeyen bir yola kopyala
SERTIFIKA = r"C:\Users\Public\cacert.pem"
shutil.copyfile(certifi.where(), SERTIFIKA)
certifi.where = lambda: SERTIFIKA
os.environ["CURL_CA_BUNDLE"] = SERTIFIKA

import pandas as pd
import requests
import yfinance as yf
from dotenv import load_dotenv

KOK = Path(__file__).resolve().parent.parent
load_dotenv(KOK / ".env")
API_KEY = os.getenv("EVDS_API_KEY")

# 1) Dolar, altın, BIST100
semboller = {"USDTRY=X": "dolar", "GC=F": "ons_altin", "XU100.IS": "bist100"}
veri = yf.download(list(semboller), start="2021-11-01", end="2026-12-01",
                   auto_adjust=True, threads=False)
piyasa = veri["Close"].rename(columns=semboller).ffill().resample("ME").last()
piyasa["gram_altin"] = piyasa["ons_altin"] * piyasa["dolar"] / 31.1035

# 2) TÜFE ve mevduat faizi
def evds(seri):
    url = ("https://evds3.tcmb.gov.tr/igmevdsms-dis/"
           f"series={seri}&startDate=01-11-2021&endDate=30-11-2026&type=json")
    cevap = requests.get(url, headers={"key": API_KEY}, timeout=30)
    cevap.raise_for_status()
    df = pd.DataFrame(cevap.json()["items"])
    return df["Tarih"], pd.to_numeric(df[seri.replace(".", "_")], errors="coerce")

tarih, tufe = evds("TP.TUKFIY2025.GENEL")
tufe.index = pd.to_datetime(tarih, format="%Y-%m")
tufe = tufe.resample("ME").last()

tarih, faiz = evds("TP.TRY.MT02")
faiz.index = pd.to_datetime(tarih, format="%d-%m-%Y")
faiz = faiz.resample("ME").mean()

sonuc = piyasa[["dolar", "gram_altin", "bist100"]].copy()
sonuc["tufe"] = tufe
sonuc["mevduat_faizi"] = faiz
sonuc.to_csv(KOK / "data" / "veri.csv", index_label="tarih")

print(sonuc.head())
print(sonuc.tail())
print("\nSatır:", len(sonuc))
print("Eksik:\n", sonuc.isna().sum())
