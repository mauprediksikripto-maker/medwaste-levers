# Langkah update repositori (urut)

1. Settings > Repository name: ganti nama (contoh: medwaste-levers). Kirim nama baru ke Claude.
2. Settings > About (ikon roda gigi di halaman utama): hapus kata "SEPS" dari Description.
3. Unggah/ganti file `CITATION.cff` (ganti NEW-REPO-NAME dengan nama baru).
4. Buka README.md > bagian Citation/Cite: ganti seluruhnya dengan isi `README_citation_section.md`. Hapus semua "Socio-Economic Planning Sciences" dan "SEPS".
5. Cari sisa jejak: di halaman repo tekan tombol "t" atau pakai kolom search "seps" / "Socio-Economic" / "Elsevier" pada docs/, notebooks/ (judul sel Colab), dan header file .py.
6. Releases > Draft a new release > tag v1.1.0 > Publish. (Saat ini Releases kosong, padahal naskah menyebut release v1.1.0.)
7. Opsional tapi disarankan: hubungkan repo ke Zenodo agar release mendapat DOI, lalu tambahkan DOI itu ke naskah.
