# Scrapping-data-kemasan-bubuk-coklat

Dashboard interaktif dan dataset CSV **tahun penuh 2025 (Jan–Des 2025)** cakupan **100% nasional Indonesia** untuk perbandingan **Coklat Instan** vs **Coklat Bubuk Murni (non-susu)**, lengkap dengan **12 bulan penuh Harga Referensi (HR) Biji Kakao Kemendag RI 2025**, volume grinding kakao **Kemenperin RI 2025**, nilai transaksi FMCG/F&B e-commerce **Compas.co.id 2025**, serta alat olah data primer CSV/JSON.

## Download CSV Langsung (2025)
- [`data/data_pembelian_coklat_2025.csv`](data/data_pembelian_coklat_2025.csv) — File gabungan lengkap 2025 dengan kolom `status_kredibilitas` dan `url_sumber`
- [`data/volume_unit_coklat_2025.csv`](data/volume_unit_coklat_2025.csv) — Estimasi volume nasional (`ton`, `juta_kg`), konversi kemasan turunan (`juta_renceng`, `juta_box`, `juta_pouch`), & grinding kakao Kemenperin 2025 (`422.176 ton`)
- [`data/harga_shopee_2025.csv`](data/harga_shopee_2025.csv) — Sampel rentang harga listing publik Shopee Indonesia (acuan 2025)
- [`data/harga_kakao_nasional_2025.csv`](data/harga_kakao_nasional_2025.csv) — Harga Referensi (HR) Biji Kakao **Kemendag RI — 12 bulan penuh Jan–Des 2025** (`Rp/kg` @JISDOR akhir 2025 `Rp16.782/USD`)
- [`data/template_kosong.csv`](data/template_kosong.csv) — Template kosong untuk olah data primer milik sendiri

## Daftar Pustaka Nasional (2025)
1. **Kementerian Perdagangan RI (Jan–Des 2025)** — *Penetapan Harga Referensi (HR) Biji Kakao Bulanan 2025* (12 bulan penuh; rata-rata `USD 8.667,50/MT` ≈ `Rp145.458/kg` @JISDOR akhir 2025 `Rp16.782`).
   - Jan 2025 (`USD 10.549,59/MT`): https://wartaekonomi.co.id/read553919/harga-referensi-biji-kakao-per-januari-2025-meningkat-3637-persen-ini-penyebabnya
   - Feb 2025 (`USD 11.102,84/MT`): https://finance.detik.com/industri/d-7759489/harga-referensi-cpo-turun-di-februari-jadi-us-955-44-mt
   - Mar 2025 (`USD 10.394,87/MT`, Kepmendag 219/2025): https://perpajakan.ddtc.co.id/id/sumber-hukum/peraturan-pusat/keputusan-menteri-perdagangan-219-tahun-2025
   - Apr 2025 (`USD 8.327,85/MT`): https://sulteng.antaranews.com/berita/343909/harga-biji-kakao-mengalami-penurunan-akibat-musim-panen
   - Mei 2025 (`USD 8.383,76/MT`): https://industri.kontan.co.id/news/harga-referensi-biji-kakao-mei-2025-naik-tipis-067-dibanding-bulan-sebelumnya
   - Jul 2025 (`USD 9.438,60/MT`, Kepmendag 1552/2025): https://peraturanpajak.com/2025/07/01/keputusan-menteri-perdagangan-republik-indonesia-nomor-1552-tahun-2025/
   - Agu 2025 (`USD 8.234,70/MT`): https://bcasekuritas.co.id/latest-news/news/harga-referensi-cpo-menguat-pada-periode-agustus-2025
   - Nov 2025 (`USD 6.374,80/MT`): https://bcasekuritas.co.id/en/latest-news/news/kemendag-suplai-naik-harga-biji-kakao-turun-145-persen
   - Des 2025 (`USD 5.977,46/MT`): https://industri.kontan.co.id/news/harga-referensi-dan-harga-patokan-ekspor-biji-kakao-turun-6-pada-desember-2025
2. **Kementerian Perindustrian RI (2025, via GemaBisnis)** — *Volume Pengolahan (Grinding) Kakao Nasional 2025 (`422.176 ton`)*.
   - https://gemabisnis.com/indonesia-perkuat-posisi-sebagai-pusat-grinding-kakao-global/
3. **Compas.co.id (Full Year 2025)** — *Total FMCG E-Commerce Indonesia (`Rp129 T`), kategori F&B (`Rp26,2 T`; S1 2025 `Rp13,6 T`)*.
   - https://compas.co.id/
4. **Bank Indonesia / StatsIndo (Des 2025)** — *Kurs JISDOR Akhir Tahun 2025 (`Rp16.782/USD`)*.
   - https://www.statsindo.com/data/ekonomi/kurs-rupiah/
5. **Market Research Future / MRFR (2025)** — *Indonesia Cocoa Ingredients Market Report* (`USD 218,58 jt` ≈ `Rp3,67 T`).
   - https://www.marketresearchfuture.com/reports/indonesia-cocoa-ingredients-market-48867
6. **IndexBox (2025)** — *Indonesia — Chocolate-Based Hot Drinks Market* (estimasi sekunder nasional `35.000–45.000 ton`).
   - https://www.indexbox.io/store/indonesia-chocolate-based-hot-drinks-market-analysis-forecast-size-trends-and-insights/

## Menjalankan Lokal
```bash
open index.html
```
