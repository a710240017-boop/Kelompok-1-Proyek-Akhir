# Daftar Halaman & Skenario Screenshot untuk Laporan LKM

Berikut daftar tangkapan layar (*screenshot*) yang disiapkan untuk dokumentasi pengumpulan **Lembar Kerja Mahasiswa (LKM) Proyek Akhir Mata Kuliah Pemrograman Web**:

### A. Halaman Publik (Tanpa Login)
1. **Beranda (`/`) — Bagian Atas**: Menampilkan Navbar (placeholder logo + menu), Hero Section dengan gradasi biru-cyan & tagline *"Temukan Event, Perluas Pengalaman."*, serta 4 kartu Statistik Dinamis.
2. **Beranda (`/`) — Bagian Tengah & Bawah**: Menampilkan 3 kartu Kategori (*Seminar*, *Workshop*, *Kompetisi*), maksimal 3 Event Unggulan dengan placeholder poster rapi, Keunggulan Website, Cara Mengikuti Event, Cuplikan Galeri, CTA, dan Footer.
3. **Tentang Kami (`/tentang-kami/`)**: Menampilkan Latar Belakang, Visi & Misi, Tujuan, Profil Tim (dengan placeholder foto bulat), dan Keunggulan Platform.
4. **Daftar Event (`/events/`)**: Menampilkan kolom Pencarian (`q`), dropdown Filter Kategori, daftar kartu event dari database, dan navigasi Pagination.
5. **Detail Event (`/events/seminar-teknologi-digital-2027/`)**: Menampilkan deskripsi lengkap, jadwal, lokasi, penyelenggara, progress bar kapasitas, badge status pendaftaran, dan penanda data contoh.
6. **Galeri (`/galeri/`)**: Menampilkan kartu dokumentasi dari database lengkap dengan placeholder rapi ketika belum ada file foto diunggah.
7. **Kontak (`/kontak/`)**: Menampilkan informasi sekretariat dan formulir pengiriman pesan kontak beserta notifikasi sukses setelah dikirim.

### B. Autentikasi & Hak Akses
8. **Halaman Registrasi (`/accounts/register/`)**: Menampilkan formulir registrasi pengguna baru (tanpa opsi pembuatan akun Admin).
9. **Halaman Login (`/accounts/login/`)**: Menampilkan formulir masuk akun.
10. **Halaman Profil Pengguna (`/accounts/profil/`)**: Menampilkan pembaruan data profil dan ubah kata sandi.
11. **Halaman Pembatasan Hak Akses (HTTP 403)**: Menampilkan penolakan akses ketika akun Participant mencoba membuka `/dashboard/admin/` atau `/events/buat/`.

### C. Ketiga Dashboard Terpisah & Fitur Utama
12. **Dashboard Participant (`/dashboard/participant/`)**: Menampilkan statistik peserta, tabel Riwayat Pendaftaran Event lengkap dengan **Kode Tiket (`EK-2027-...`)**, dan rekomendasi event.
13. **Pendaftaran Event Berhasil & Pencegahan Pendaftaran Ganda**: Tangkapan layar halaman Detail Event setelah peserta mendaftar yang menampilkan kotak *"Anda Sudah Terdaftar"* beserta pesan notifikasi.
14. **Dashboard Organizer (`/dashboard/organizer/`)**: Menampilkan metrik khusus milik Organizer, tabel event miliknya (termasuk status *Menunggu Admin* / *Disetujui*), pendaftar terbaru, dan galeri miliknya.
15. **CRUD Pengelolaan Event (`/events/buat/`, `/events/<slug>/edit/`, `/events/<slug>/hapus/`, `/events/<slug>/peserta/`)**: Menampilkan form validasi pembuatan event, konfirmasi penghapusan, dan pengelolaan presensi peserta terdaftar.
16. **CRUD Galeri (`/galeri/tambah/`, `/galeri/<id>/edit/`, `/galeri/<id>/hapus/`)**: Menampilkan proses unggah/edit/hapus dokumentasi oleh Organizer atau Admin.
17. **Dashboard Admin (`/dashboard/admin/`) & Sub-menu Pengelolaan**: Menampilkan antrean persetujuan event (*Setujui / Tolak*), pengelolaan pengguna, pengelolaan kategori, pendaftaran, dan pembacaan pesan kontak pengunjung.
18. **Panel Django Admin (`/admin/`)**: Menampilkan kedelapan model yang telah terdaftar lengkap dengan kolom `list_display`, `search_fields`, dan `list_filter`.
