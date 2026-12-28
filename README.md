# Scrapping-data-kemasan-bubuk-coklat

Dashboard interaktif dan dataset CSV tahun **2026** perbandingan **Coklat Instan** vs **Coklat Bubuk Murni (non-susu)** di **Indonesia** (offline + online nasional), dilengkapi tabel sampel rentang harga ritel daring Shopee, grafik harga kakao global live (`Yahoo Finance API`), serta alat olah data primer CSV/JSON.

> **Catatan Metodologi untuk Skripsi / Karya Ilmiah:** Judul dashboard dikoreksi menjadi **"di Indonesia (2026)"** (bukan "di Shopee") karena angka volume nasional berasal dari data sekunder agregat Indonesia, bukan hasil *scraping* langsung Shopee. Untuk data primer khusus Shopee per SKU, kumpulkan observasi manual/API resmi berlisensi lalu unggah lewat Tab 4.

## Download CSV Langsung
- [`data/data_pembelian_coklat_2026.csv`](data/data_pembelian_coklat_2026.csv) — File gabungan lengkap dengan kolom `status_kredibilitas` dan `url_sumber`
- [`data/volume_unit_coklat_2026.csv`](data/volume_unit_coklat_2026.csv) — Estimasi volume nasional (`ton`, `juta_kg`) & konversi kemasan turunan (`juta_renceng`, `juta_box`, `juta_pouch`)
- [`data/harga_shopee_2026.csv`](data/harga_shopee_2026.csv) — Sampel rentang harga listing publik Shopee Indonesia 2026
- [`data/harga_kakao_live_2026.csv`](data/harga_kakao_live_2026.csv) — Deret waktu harga biji kakao global 2026 (`Rp/kg`, `USD/ton`, `USD/IDR`)
- [`data/template_kosong.csv`](data/template_kosong.csv) — Template kosong untuk olah data primer Shopee milik sendiri

## Daftar Sumber Kredibel (Daftar Pustaka)
1. **Compas.co.id & Databoks Katadata (26 Agustus 2026)** — *Penjualan FMCG di E-Commerce Indonesia Meningkat pada Semester I 2026* (`Rp88,4 T` total FMCG, `Rp20,6 T` F&B, Shopee memimpin).
   - Databoks: https://databoks.katadata.co.id/teknologi-telekomunikasi/statistik/6a8e95e655bfe/penjualan-fmcg-di-e-commerce-indonesia-meningkat-pada-semester-i-2026
   - Compas: https://compas.co.id/article/fmcg-e-commerce-tembus-88trilliun/
2. **Euromonitor International (via GII Research, 2026)** — *Hot Drinks in Indonesia* (`Rp110,1 T` proyeksi nilai ritel minuman panas nasional).
   - https://www.giiresearch.com/report/eo2211407-hot-drinks-indonesia.html
3. **IndexBox (2026)** — *Indonesia — Chocolate-Based Hot Drinks Market: Analysis, Forecast, Size, Trends and Insights* (estimasi sekunder pasar nasional & skala volume).
   - https://www.indexbox.io/store/indonesia-chocolate-based-hot-drinks-market-analysis-forecast-size-trends-and-insights/
4. **Market Research Future / MRFR** — *Indonesia Cocoa Ingredients Market Report* (estimasi sekunder & proyeksi industri `±Rp4,15 T`).
   - https://www.marketresearchfuture.com/reports/indonesia-cocoa-ingredients-market-48867
5. **Yahoo Finance Chart API (24 Desember 2026)** — *ICE Cocoa Futures (`CC=F`) & Kurs `USDIDR=X`*.
   - https://finance.yahoo.com/quote/CC=F/
   - https://finance.yahoo.com/quote/USDIDR=X/

*Catatan kebaruan data:* Angka konsumsi cokelat per kapita `0,5 kg` dari pemberitaan Kemenperin/detikFinance (17 September 2015) sengaja dikeluarkan dari dataset 2026 karena sudah berusia >5 tahun. Untuk kutipan skripsi, rekomendasikan **Compas/Katadata S1 2026** dan **Yahoo Finance API** sebagai sumber utama serta **BPS / publikasi resmi Kemenperin terbaru** atau **observasi primer** untuk validasi tingkat unit per SKU.

## Menjalankan Secara Lokal
```bash
python3 server.py --port 8765
# buka http://127.0.0.1:8765
```
