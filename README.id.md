<div align="center">

# Cgat

**Cgat memeriksa link sebelum kamu membukanya.**

[English](README.md) · **Bahasa Indonesia** · [Website](https://sndirian.id/cgat)

[![Status: pre-release](https://img.shields.io/badge/status-pre--release-orange)](#yang-sudah-jalan-dan-yang-menyusul)
[![Android 10 ke atas](https://img.shields.io/badge/Android-10%2B-3DDC84)](#kapan-bisa-dipakai)
[![Android checks](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/android.yml/badge.svg)](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/android.yml)
[![Rust checks](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/rust.yml/badge.svg)](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/rust.yml)
[![Lisensi: MPL-2.0](https://img.shields.io/badge/licence-MPL--2.0-blue.svg)](LICENSE)

</div>

<p align="center"><img src="docs/assets/how-cgat-works-id.webp" width="300" alt="Seorang ibu di teras rumah dapat SMS soal transaksi rekening dengan link https://bcа.co.id/blokir, ditulis pakai huruf а Sirilik jadi kelihatan seperti bca.co.id. Dia mengetuknya, dan layar blokir merah Cgat bilang 'Cgat memblokir link ini': alamatnya meniru situs asli pakai huruf yang cuma kelihatan sama. Dia mengetuk Tutup dan kembali ke chat."></p>

> [!WARNING]
> **Cgat belum siap dipakai.** Cgat belum ada di Google Play dan belum ada versi yang bisa diunduh. Untuk sekarang Cgat cuma memblokir satu jenis alamat web yang rusak, dan link lainnya dapat peringatan "tidak bisa membaca link". Cgat juga belum membuka link apa pun, jadi jangan jadikan Cgat browser utama dulu ya.

## Kenapa ada Cgat

Ada pesan masuk di aplikasi chat. Katanya kamu menang hadiah, atau paketmu tertahan, atau rekening bankmu bermasalah. Ada link yang tinggal diketuk.

Link penipuan kayak gini meniru bank, dompet digital, kurir, operator seluler, sampai bansos, jadi kelihatannya asli. Cgat dibuat untuk memeriksa setiap link yang kamu ketuk, langsung di HP kamu, sebelum halamannya terbuka.

## Yang bakal kamu lihat

| Kamu mengetuk | Yang muncul di Cgat | Sudah jalan? |
|---|---|---|
| Link dengan alamat web rusak yang nggak dipakai situs asli | Layar merah **Cgat memblokir link ini**, dengan satu tombol, **Tutup** | Sudah |
| Link lainnya | Peringatan **Cgat tidak bisa membaca link ini**, dengan **Jangan buka** dan **Salin link** | Sudah. Untuk sekarang semua link lain berhenti di sini |
| Link yang ada di daftar penipuan, atau yang dibuat mirip situs asli | Layar blokir atau peringatan | Belum |
| Link yang aman | Nggak ada. Linknya langsung kebuka di browser yang biasa kamu pakai | Belum |

## Cara kerjanya gimana?

1. Kamu jadikan Cgat browser utama. Browser yang biasa kamu pakai tetap ada.
2. Kamu mengetuk link di aplikasi chat, SMS atau email. Android mengirim link itu ke Cgat dulu.
3. Cgat memeriksa link itu langsung di HP kamu.
4. Link yang aman nanti diteruskan ke browser yang biasa kamu pakai, tanpa layar tambahan (belum dibuat). Selain itu, kamu dapat peringatan atau layar blokir.

Nanti Cgat juga memeriksa link pakai daftar situs penipuan. Daftarnya diunduh otomatis di belakang layar. Daftar itu ditandatangani secara digital, jadi Cgat bisa tau daftarnya asli sebelum dipakai.

## Link kamu diapain sama Cgat?

- **Cgat nggak pernah menyimpan link.** Nggak ada log, file, database atau laporan crash yang berisi link kamu. Build-nya gagal kalau ada yang menambahkan kode pencatat log.
- **Sekarang nggak ada data yang keluar dari HP kamu.** Aplikasinya nggak punya izin internet.
- **Cgat nggak bisa membaca pesanmu.** Cgat nggak punya izin membaca pesan, kontak atau notifikasi. Cgat cuma dapat link waktu kamu mengetuknya.
- **Tanpa iklan dan tanpa pelacakan.** Cgat nggak memakai SDK iklan, analitik atau atribusi. Build-nya gagal kalau ada yang masuk.

Nanti Cgat akan online untuk beberapa hal. Waktu mengunduh daftar penipuan, Cgat nggak mengirim apa pun soal link kamu. Pemeriksaan tambahan yang bisa kamu pilih, misalnya umur sebuah situs, cuma mengirim nama situsnya atau link pendeknya, nggak pernah link lengkapnya. Untuk `kirim.toko.example/resi/JX8812?nama=sari`, yang dikirim paling banyak cuma `kirim.toko.example`. Layanan pemeriksanya tetap melihat alamat IP kamu, sama seperti koneksi internet lain. Pemeriksaan ini bisa kamu matikan. Laporan crash mati sampai kamu sendiri yang menyalakannya.

Aturan privasi lengkapnya ada di [`_shared/05-privacy.md`](_shared/05-privacy.md) (dalam Bahasa Inggris).

## Yang sudah jalan dan yang menyusul

- [x] Menerima setiap link web yang kamu ketuk, kalau Cgat jadi browser utama
- [x] Membaca link dengan cara yang sama seperti browser, jadi Cgat memeriksa situs yang sama dengan yang akan dibuka browser kamu
- [x] Memblokir alamat web yang ditulis dalam bentuk rusak yang nggak dipakai situs asli
- [x] Layar peringatan dan layar blokir, dalam Bahasa Indonesia dan Bahasa Inggris
- [ ] Memeriksa link pakai daftar situs penipuan
- [ ] Mengenali alamat yang dibuat mirip situs asli. Yang kelihatan persis sama diblokir, yang lainnya dapat peringatan
- [ ] Membuka link aman di browser yang biasa kamu pakai, tanpa layar tambahan
- [ ] Mengunduh daftar penipuan di belakang layar
- [ ] Pengaturan
- [ ] Mencegah aplikasi lain menutupi layar peringatan Cgat
- [ ] Rilis pertama, sebagai open beta di GitHub dan peluncuran di Product Hunt
- [ ] Versi iPhone

## Kapan bisa dipakai?

Belum ada tanggalnya. Rilis pertama nanti berupa open beta di GitHub, untuk Android 10 ke atas. Cgat juga akan diluncurkan di Product Hunt. Versi iPhone menyusul.

Biar tau waktu rilisnya keluar, masuk ke GitHub lalu ketuk **Watch** di bagian atas halaman ini. Pilih **Custom**, centang **Releases**, lalu ketuk **Apply**.

Punya pertanyaan atau ide? Tulis di [Discussions](https://github.com/khrisnagunanasurya/Cgat/discussions), boleh pakai Bahasa Indonesia atau Bahasa Inggris. Ada juga halaman tentang Cgat di [sndirian.id/cgat](https://sndirian.id/cgat).

## Pertanyaan

<details>
<summary>Kenapa Cgat minta dijadikan browser utama?</summary>

Android mengirim setiap link yang kamu ketuk ke browser utama. Cuma di situ Cgat bisa memeriksa link sebelum halamannya terbuka. Browser yang biasa kamu pakai tetap ada, dan nanti Cgat meneruskan link yang aman ke sana. Bagian itu belum dibuat, jadi jangan ganti dulu ya.

</details>

<details>
<summary>Gratis?</summary>

Iya. Cgat gratis, tanpa iklan, dan open source dengan lisensi [Mozilla Public License 2.0](LICENSE).

Kalau mau dukung pengembangannya, bisa lewat [Trakteer](https://trakteer.id/khrisnagunanasurya).

</details>

<details>
<summary>Aplikasinya pakai bahasa apa?</summary>

Bahasa Indonesia, dengan Bahasa Inggris sebagai pilihan kedua.

</details>

<details>
<summary>Cgat memblokir situs yang aman, atau meloloskan penipuan. Aku harus gimana?</summary>

Pakai [formulir Wrong verdict](https://github.com/khrisnagunanasurya/Cgat/issues/new?template=wrong_verdict.yml). Tulis nama situsnya saja, dengan titiknya di dalam kurung (`contoh[.]com`), jangan link lengkapnya. Semua orang bisa membaca issue, dan link dari pesan asli bisa berisi nama, nomor HP atau kode OTP kamu.

</details>

## Untuk developer

Kalau kamu cuma mau pakai Cgat, sampai sini saja cukup. Bagian teknis lengkapnya (cara kerja kode, cara build dan tes, struktur repo, aturan kode) ada di [README bahasa Inggris](README.md#for-developers).

Singkatnya, engine pemeriksa link ditulis dengan Rust di `rust/`, dan aplikasinya Kotlin Multiplatform. Untuk build dan tes:

```sh
./gradlew :androidApp:assembleDebug   # APK debug
cd rust && cargo test --locked        # tes engine; jalankan semua perintah cargo dari rust/
```

## Mau bantu?

Perbaikan bug, laporan Wrong verdict dan ide semuanya diterima. Issue boleh ditulis dalam Bahasa Indonesia atau Bahasa Inggris.

- Kalau mau ikut menulis kode, baca [CONTRIBUTING.md](CONTRIBUTING.md) (dalam Bahasa Inggris) sebelum membuka pull request.
- Pertanyaan dan ide bisa ditulis di [Discussions](https://github.com/khrisnagunanasurya/Cgat/discussions).
- Kalau Cgat memperingatkan situs yang aman atau meloloskan penipuan, pakai [formulir Wrong verdict](https://github.com/khrisnagunanasurya/Cgat/issues/new?template=wrong_verdict.yml). Tulis domainnya saja, dengan titiknya di dalam kurung (`contoh[.]com`), jangan link lengkapnya.

Semua orang di proyek ini mengikuti [kode etik](CODE_OF_CONDUCT.md). Terjemahan resminya ada di [sini](https://www.contributor-covenant.org/id/version/2/1/code_of_conduct/).

## Keamanan

Menemukan celah keamanan? Laporkan secara privat lewat [halaman ini](https://github.com/khrisnagunanasurya/Cgat/security/advisories/new), jangan di issue publik. Apa saja yang termasuk ada di [SECURITY.md](SECURITY.md).

## Kredit

Aplikasinya memakai font Plus Jakarta Sans. Tes engine memakai data dari web-platform-tests, Unicode, Phishing.Database, Majestic Million dan Wikidata. Daftar lengkap tiap sumber beserta lisensinya ada di [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Lisensi

Cgat memakai lisensi [Mozilla Public License 2.0](LICENSE). File dari pihak lain tetap memakai lisensinya sendiri, daftarnya ada di [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
