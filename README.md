# Scrapping-data-kemasan-bubuk-coklat

Dashboard interaktif dan dataset CSV tahun **2026** perbandingan **Coklat Instan** vs **Coklat Bubuk Murni (non-susu)** di Indonesia / Shopee, dilengkapi konektor API lokal (`server.py`) untuk harga kakao live dan importer CSV/JSON.

## Download CSV Langsung
- [`data/data_pembelian_coklat_2026.csv`](data/data_pembelian_coklat_2026.csv) — File gabungan lengkap (volume/unit 2026, total nilai terjual 2026, rentang harga Shopee 2026, dan harga kakao live 2026)
- [`data/volume_unit_coklat_2026.csv`](data/volume_unit_coklat_2026.csv) — Estimasi volume/unit Coklat Instan vs Coklat Bubuk 2026 (`ton`, `juta kg`, `est. renceng 250 g`, `est. box 165 g`, `est. pouch 1 kg`)
- [`data/harga_shopee_2026.csv`](data/harga_shopee_2026.csv) — Rentang harga listing publik Shopee 2026 (`per paket`, `per 100 g`, `per porsi`)
- [`data/harga_kakao_live_2026.csv`](data/harga_kakao_live_2026.csv) — Harga biji kakao global 2026 (Yahoo Finance API `CC=F` + `USDIDR=X`)
- [`data/template_kosong.csv`](data/template_kosong.csv) — Template kosong untuk mengunggah hasil ekspor Shopee milik sendiri

## Cara Menjalankan Lokal
1. Mode statis offline: buka `index.html` langsung di browser.
2. Mode live API harga kakao (`Yahoo Finance`):
   ```bash
   python3 server.py --port 8765
   # buka http://127.0.0.1:8765
   ```
3. Agregator CLI CSV/JSON hasil ekspor Shopee:
   ```bash
   python3 analyze_shopee_csv.py data/sample_format_simulasi.csv --out data/summary.json
   ```
4. Konektor API Shopee pihak ketiga opsional (membutuhkan API key sendiri, tidak melewati CAPTCHA/anti-bot):
   ```bash
   APIFY_TOKEN="..." APIFY_SHOPEE_ACTOR_ID="owner~actor" python3 server.py --port 8765
   ```

## Catatan Transparansi Data
- Angka volume/unit nasional berasal dari **IndexBox** (offline + online Indonesia, bukan hitungan kasir live Shopee) dan konversi berat kemasan standar diberi label `estimasi_turunan`.
- **Compas.co.id / Katadata S1 2026**: total FMCG e-commerce `Rp88,4 T`, F&B `Rp20,6 T` (Shopee memimpin).
- **Euromonitor 2026**: ritel minuman panas nasional `Rp110,1 T`.
- **Market Research Future (proyeksi 2026)**: pasar cocoa ingredients `Rp4,15 T` (konversi kurs live `Rp18.450`).
- **Yahoo Finance Chart API (2026)**: harga biji kakao global `CC=F` + kurs `USDIDR=X` dalam `Rp/kg`.
- Untuk angka checkout/unit terjual riil per SKU Shopee, unggah file ekspor CSV/JSON pada Tab 4 dashboard.
