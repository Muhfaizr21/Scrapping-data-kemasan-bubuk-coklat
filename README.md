# Scrapping-data-kemasan-bubuk-coklat

Dashboard interaktif dan dataset CSV **100% cakupan nasional Indonesia (2026)** perbandingan **Coklat Instan** vs **Coklat Bubuk Murni (non-susu)**, dilengkapi tabel sampel harga ritel daring Shopee Indonesia, harga biji kakao domestik **Bappebti & Kemendag RI**, serta alat olah data primer CSV/JSON. Seluruh data bursa luar negeri (`Yahoo Finance CC=F`) telah dihapus.

## Download CSV Langsung
- [`data/data_pembelian_coklat_2026.csv`](data/data_pembelian_coklat_2026.csv) — File gabungan lengkap dengan kolom `status_kredibilitas` dan `url_sumber`
- [`data/volume_unit_coklat_2026.csv`](data/volume_unit_coklat_2026.csv) — Estimasi volume nasional (`ton`, `juta_kg`) & konversi kemasan turunan (`juta_renceng`, `juta_box`, `juta_pouch`)
- [`data/harga_shopee_2026.csv`](data/harga_shopee_2026.csv) — Sampel rentang harga listing publik Shopee Indonesia 2026
- [`data/harga_kakao_nasional_2026.csv`](data/harga_kakao_nasional_2026.csv) — Harga biji kakao tingkat petani domestik (**Bappebti**) & Harga Referensi nasional (**Kemendag RI 2026**)
- [`data/template_kosong.csv`](data/template_kosong.csv) — Template kosong untuk olah data primer milik sendiri

## Daftar Pustaka Nasional (2026)
1. **Compas.co.id & Databoks Katadata (26 Agustus 2026)** — *Penjualan FMCG di E-Commerce Indonesia Meningkat pada Semester I 2026* (`Rp88,4 T` total FMCG, `Rp20,6 T` F&B, Shopee memimpin).
   - Databoks: https://databoks.katadata.co.id/teknologi-telekomunikasi/statistik/6a8e95e655bfe/penjualan-fmcg-di-e-commerce-indonesia-meningkat-pada-semester-i-2026
   - Compas: https://compas.co.id/article/fmcg-e-commerce-tembus-88trilliun/
2. **Bappebti Kementerian Perdagangan RI (2026)** — *Sistem Informasi Harga Komoditi Tingkat Petani — Biji Kakao* (`Rp54.500–55.000/kg`).
   - https://infoharga.bappebti.go.id/harga_komoditi_petani
3. **Kemendag RI (Apr–Des 2026)** — *Penetapan Harga Referensi (HR) & HPE Biji Kakao Indonesia 2026* (dikutip Antara News, DDTC News, Jawa Pos, BCA Sekuritas).
   - Antara (Des 2026): https://www.antaranews.com/berita/5889615/panen-di-afrika-barat-picu-penurunan-harga-referensi-biji-kakao
   - DDTC News (Nov 2026): https://news.ddtc.co.id/data-alat/pungutan-komoditas/1823759/harga-referensi-turun-tarif-bea-keluar-cpo-november-jadi-us124mt
   - Jawa Pos (Agu 2026): https://radarsurabayabisnis.jawapos.com/industri-perdagangan/2608030002/harga-referensi-cpo-agustus-2026-turun-biji-kakao-melambung-tinggi
   - BCA Sekuritas (Apr 2026): https://bcasekuritas.co.id/latest-news/news/kemendag-surplus-pasokan-sebabkan-harga-biji-kakao-turun
4. **Euromonitor International (via GII Research, 2026)** — *Hot Drinks in Indonesia* (`Rp110,1 T` proyeksi nilai ritel minuman panas nasional).
   - https://www.giiresearch.com/report/eo2211407-hot-drinks-indonesia.html
5. **IndexBox (2026)** — *Indonesia — Chocolate-Based Hot Drinks Market: Analysis, Forecast, Size, Trends and Insights* (estimasi sekunder pasar nasional `35.000–45.000 ton`).
   - https://www.indexbox.io/store/indonesia-chocolate-based-hot-drinks-market-analysis-forecast-size-trends-and-insights/
6. **Market Research Future / MRFR** — *Indonesia Cocoa Ingredients Market Report* (estimasi sekunder & proyeksi industri Indonesia `±Rp4,15 T`).
   - https://www.marketresearchfuture.com/reports/indonesia-cocoa-ingredients-market-48867

## Menjalankan Lokal
```bash
open index.html
# atau dengan server lokal untuk uji konektor API opsional:
python3 server.py --port 8765
```
