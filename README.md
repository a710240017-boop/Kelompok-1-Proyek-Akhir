# EventKita.id — Platform Informasi dan Pengelolaan Event Kampus

> **Tagline:** *Temukan Event, Perluas Pengalaman.*  
> **Proyek Akhir Mata Kuliah Pemrograman Web (Sesuai Ketentuan LKM)**

**EventKita.id** adalah aplikasi web lengkap berbasis **Python** dan **Django (Arsitektur MVT)** yang dirancang sebagai pusat informasi serta pengelolaan kegiatan kampus meliputi **Seminar**, **Workshop**, dan **Kompetisi**. Aplikasi dilengkapi autentikasi multi-peran (*Admin*, *Organizer*, dan *Participant*), persetujuan publikasi kegiatan, sistem pendaftaran peserta dengan transaksi atomik database, galeri dokumentasi dengan sistem placeholder rapi, serta layanan pesan kontak.

---

## 1. Teknologi & Spesifikasi Teknis

- **Backend Framework:** Python 3.10+ & Django 5.1 (Arsitektur MVT)
- **Database:** SQLite (`db.sqlite3`) melalui Django ORM (8 Model Relasional)
- **Template Engine:** Django Template Language (pewarisan template, partial components, context processor)
- **Frontend:** HTML5 Semantik, CSS3 Responsif (Warna utama `#2563EB`, biru gelap `#1D4ED8`, aksen `#38BDF8`, gradasi biru–cyan, font *Plus Jakarta Sans* & *Inter*), dan Vanilla JavaScript
- **Keamanan:** Django Authentication, Password Hashing (`PBKDF2`), CSRF Protection, Role-Based Access Control (RBAC), Validasi Kepemilikan Data, dan konfigurasi `DEBUG=False` berbasis Environment Variables untuk production
- **Aset Visual:** Seluruh area logo dan foto menggunakan komponen **placeholder CSS rapi** tanpa gambar buatan, dengan folder `static/` dan `media/` yang telah disiapkan untuk penambahan aset asli di kemudian hari

---

## 2. Struktur Folder Proyek

```text
eventkita/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── pythonanywhere_wsgi.py          # Template WSGI siap pakai untuk PythonAnywhere
├── README.md
├── docs/                           # Dokumentasi Teknis Lengkap LKM
│   ├── ERD_DATABASE.md
│   ├── ARSITEKTUR_MVT_DAN_ALUR.md
│   ├── AUTENTIKASI_DAN_HAK_AKSES.md
│   ├── PANDUAN_HOSTING_PYTHONANYWHERE.md
│   └── DAFTAR_SCREENSHOT_LKM.md
├── eventkita/                      # Konfigurasi Utama Proyek Django
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── core/                           # Beranda, Tentang Kami, Notifikasi, Handler 403/404
├── accounts/                       # Registrasi, Login, Logout, Profil, Decorator RBAC, setup_demo
├── events/                         # Kategori, Event, Pendaftaran Atomik, CRUD Event, seed_data
├── gallery/                        # Galeri Dokumentasi & CRUD Upload/Edit/Hapus Foto
├── contact/                        # Halaman Kontak & Penyimpanan Pesan Pengunjung
├── dashboard/                      # Tiga Dashboard Terpisah (Admin, Organizer, Participant)
├── templates/                      # Seluruh Template HTML (base, partials, dan per aplikasi)
├── static/                         # File Statis
│   ├── css/style.css
│   ├── js/main.js
│   └── images/.gitkeep             # Disiapkan untuk penambahan logo/ilustrasi
└── media/                          # Direktori Unggahan Pengguna
    ├── events/.gitkeep
    ├── gallery/.gitkeep
    └── profiles/.gitkeep
```

---

## 3. Cara Menjalankan Proyek Secara Lokal

### Langkah 1 — Siapkan Virtual Environment & Dependensi
```bash
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Linux / macOS:
# source venv/bin/activate

pip install -r requirements.txt
```

### Langkah 2 — Konfigurasi File `.env` Lokal
Salin `.env.example` menjadi `.env` dan pastikan untuk pengembangan lokal menggunakan `DJANGO_DEBUG=True`:
```env
DJANGO_SECRET_KEY=ganti-dengan-kunci-acak-lokal-anda
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
```

### Langkah 3 — Jalankan Migrasi, Akun Demo Lokal, dan Data Awal
```bash
python manage.py migrate
python manage.py setup_demo
python manage.py seed_data
```
- `seed_data` bersifat **idempoten** (aman dijalankan berulang kali tanpa menggandakan kategori maupun event contoh).
- Ketiga event awal ditandai secara jelas sebagai **Data Contoh / Demonstrasi** (bukan jadwal resmi kampus).

### Langkah 4 — Jalankan Server Lokal
```bash
python manage.py runserver
```
Buka browser pada alamat: `http://127.0.0.1:8000/`

---

## 4. Akun Demonstrasi Lokal (`DEBUG=True` Saja)

Perintah `python manage.py setup_demo` menyediakan tiga akun uji coba **khusus lingkungan lokal (`DEBUG=True`)**:

| Peran | Username | Password | Dashboard Tujuan |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `EventKitaLocal#2027` | `/dashboard/admin/` & `/admin/` |
| **Organizer** | `organizer` | `OrganizerEvent#2027` | `/dashboard/organizer/` |
| **Participant** | `peserta` | `PesertaEvent#2027` | `/dashboard/participant/` |

> **Ketentuan Keamanan Akun Demo:**
> - `setup_demo` menggunakan password hashing Django (`set_password`) dan **tidak menimpa password** akun yang sudah ada.
> - `setup_demo` otomatis **menolak dijalankan apabila `DEBUG=False`**.
> - **Jangan pernah** menggunakan kredensial demo di atas pada server hosting publik/production.

---

## 5. Daftar Halaman & Rute URL Utama

| Halaman / Fitur | URL | Akses |
| :--- | :--- | :--- |
| Beranda | `/` | Publik |
| Tentang Kami | `/tentang-kami/` | Publik |
| Daftar Event (Search, Filter Kategori, Pagination) | `/events/` | Publik |
| Detail Event & Pendaftaran Peserta | `/events/<slug>/` | Publik (Daftar: Login Participant) |
| Pengelolaan Event (CRUD) | `/events/kelola/`, `/events/buat/`, `/events/<slug>/edit/`, `/events/<slug>/hapus/` | Organizer (Miliknya) & Admin |
| Daftar & Presensi Peserta Event | `/events/<slug>/peserta/` | Organizer (Miliknya) & Admin |
| Galeri Dokumentasi & CRUD Foto | `/galeri/`, `/galeri/tambah/`, `/galeri/<id>/edit/`, `/galeri/<id>/hapus/` | Lihat: Publik; CRUD: Organizer (Miliknya) & Admin |
| Kontak & Pengiriman Pesan | `/kontak/` | Publik |
| Registrasi, Login, Logout, Profil | `/accounts/register/`, `/accounts/login/`, `/accounts/logout/`, `/accounts/profil/` | Publik / Pengguna Login |
| Pusat Notifikasi Pengguna | `/notifikasi/` | Pengguna Login |
| Dashboard Admin | `/dashboard/admin/` (+ sub-menu Pengguna, Kategori, Pendaftaran, Pesan) | Khusus Admin |
| Dashboard Organizer | `/dashboard/organizer/` | Khusus Organizer |
| Dashboard Participant | `/dashboard/participant/` | Khusus Participant |
| Panel Django Admin | `/admin/` | Khusus Admin (Superuser/Staff) |

---

## 6. Delapan Model Database & Ringkasan ERD

1. **`User`** (`django.contrib.auth.models.User`): Akun autentikasi utama pengguna.
2. **`Profile`** (`accounts.models.Profile`): Relasi `OneToOneField` ke `User`, menyimpan `role` (`admin`, `organizer`, `participant`), institusi, NIM/NIP, telepon, bio, dan foto profil.
3. **`Kategori`** (`events.models.Kategori`): Klasifikasi kegiatan (`Seminar`, `Workshop`, `Kompetisi`).
4. **`Event`** (`events.models.Event`): Relasi `ForeignKey` ke `Kategori` dan `User` (penyelenggara), menyimpan jadwal, lokasi, kapasitas, batas pendaftaran, serta status persetujuan (`pending`, `approved`, `rejected`).
5. **`Pendaftaran`** (`events.models.Pendaftaran`): Relasi `ForeignKey` ke `Event` dan `User` (peserta), dilengkapi `kode_tiket` unik serta `UniqueConstraint(fields=['event', 'peserta'])` untuk mencegah pendaftaran ganda.
6. **`Galeri`** (`gallery.models.Galeri`): Relasi `ForeignKey` ke `Event` (opsional) dan `User` (pengunggah), menyimpan judul, keterangan, dan file foto.
7. **`PesanKontak`** (`contact.models.PesanKontak`): Menyimpan pesan formulir kontak pengunjung beserta status baca.
8. **`Notifikasi`** (`core.models.Notifikasi`): Relasi `ForeignKey` ke `User` untuk pemberitahuan aktivitas sistem.

Dokumentasi visual ERD lengkap tersedia pada [`docs/ERD_DATABASE.md`](docs/ERD_DATABASE.md).

---

## 7. Dokumentasi Lengkap LKM & Kesiapan Hosting

Seluruh dokumen pelengkap proyek akhir telah disiapkan pada direktori `docs/`:
- **ERD & Spesifikasi Tabel Database:** [`docs/ERD_DATABASE.md`](docs/ERD_DATABASE.md)
- **Arsitektur Django MVT & Penjelasan Alur Kerja Aplikasi:** [`docs/ARSITEKTUR_MVT_DAN_ALUR.md`](docs/ARSITEKTUR_MVT_DAN_ALUR.md)
- **Dokumentasi Autentikasi & Matriks Hak Akses:** [`docs/AUTENTIKASI_DAN_HAK_AKSES.md`](docs/AUTENTIKASI_DAN_HAK_AKSES.md)
- **Panduan Upload GitHub & Deployment PythonAnywhere (`DEBUG=False`):** [`docs/PANDUAN_HOSTING_PYTHONANYWHERE.md`](docs/PANDUAN_HOSTING_PYTHONANYWHERE.md)
- **Daftar Halaman untuk Screenshot Laporan LKM:** [`docs/DAFTAR_SCREENSHOT_LKM.md`](docs/DAFTAR_SCREENSHOT_LKM.md)

---

## 8. Pengujian Sistem

Untuk menjalankan seluruh pengujian otomatis (mencakup registrasi & pemblokiran registrasi admin, login/logout, profil, `setup_demo`, `seed_data`, CRUD event & kepemilikan data, persetujuan admin, transaksi pendaftaran event & kuota, pencarian/filter/pagination, CRUD galeri & placeholder, pesan kontak, isolasi ketiga dashboard, serta registrasi 8 model di Django Admin):

```bash
python manage.py test -v 2
```
