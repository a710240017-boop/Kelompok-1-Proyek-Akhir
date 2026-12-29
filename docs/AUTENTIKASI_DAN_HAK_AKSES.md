# Dokumentasi Autentikasi dan Hak Akses (RBAC) — EventKita.id

Sistem keamanan **EventKita.id** dibangun di atas **Django Authentication** yang diperluas dengan model `Profile` (`OneToOneField` ke `User`) serta decorator pemeriksaan hak akses pada `accounts/decorators.py`.

---

## 1. Jenis Akun & Cara Pembuatan

| Jenis Akun | Nilai `role` | Cara Pembuatan | URL Dashboard Khusus |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | Melalui `python manage.py createsuperuser` (atau akun demo lokal saat `DEBUG=True`) | `/dashboard/admin/` |
| **Organizer** | `organizer` | Registrasi akun Organizer atau penetapan role oleh Admin | `/dashboard/organizer/` |
| **Participant** | `participant` | Formulir registrasi publik `/accounts/register/` (pilihan default) | `/dashboard/participant/` |
| **Pengunjung (Guest)** | *(Belum login)* | Mengakses website tanpa sesi login | *(Tidak ada)* |

> **Proteksi Registrasi Publik:** Formulir `/accounts/register/` (`RegisterForm`) secara eksplisit memblokir nilai `role=admin` baik pada pilihan field, metode `clean_role()`, pemeriksaan raw POST data, maupun pemaksaan `is_staff=False` dan `is_superuser=False` saat penyimpanan objek `User`.

---

## 2. Matriks Hak Akses Fitur

| Fitur / Halaman | Pengunjung | Participant | Organizer | Admin |
| :--- | :-: | :-: | :-: | :-: |
| Melihat Beranda, Tentang Kami, Daftar & Detail Event (Disetujui) | Ya | Ya | Ya | Ya |
| Pencarian & Filter Kategori Event | Ya | Ya | Ya | Ya |
| Melihat Galeri Dokumentasi | Ya | Ya | Ya | Ya |
| Mengirim Pesan Kontak (`/kontak/`) | Ya | Ya | Ya | Ya |
| Registrasi, Login, Logout, Ubah Profil & Password Sendiri | Registrasi/Login | Ya | Ya | Ya |
| Mendaftar sebagai Peserta Event & Riwayat Tiket | Tidak (Wajib Login) | **Ya** | Tidak | Tidak |
| Membuat Event Baru (`/events/buat/`) | Tidak | Tidak (403) | **Ya** *(Status Pending)* | **Ya** *(Langsung Aktif)* |
| Mengedit & Menghapus Event | Tidak | Tidak (403) | **Hanya Miliknya** | **Semua Event** |
| Melihat & Mengelola Kehadiran Peserta Event | Tidak | Tidak (403) | **Hanya Event Miliknya** | **Semua Event** |
| Menyetujui / Menolak Event & Mengatur Event Unggulan | Tidak | Tidak (403) | Tidak (403) | **Ya** |
| Upload, Edit, & Hapus Foto Galeri | Tidak | Tidak (403) | **Hanya Miliknya** | **Semua Galeri** |
| Mengelola Kategori, Pengguna, Seluruh Pendaftaran, & Pesan Kontak | Tidak | Tidak (403) | Tidak (403) | **Ya** |
| Akses Panel `/admin/` (Django Admin) | Tidak | Tidak | Tidak | **Ya** |

---

## 3. Keamanan Kredensial & Akun Demonstrasi Lokal

1. **Password Hashing**: Seluruh kata sandi pengguna disimpan menggunakan algoritma hashing bawaan Django (`PBKDF2-SHA256`) melalui `UserCreationForm` atau `user.set_password()`. Tidak ada kata sandi yang disimpan sebagai teks biasa.
2. **Pembatasan `setup_demo`**:
   - Perintah `python manage.py setup_demo` memeriksa `settings.DEBUG` terlebih dahulu.
   - Apabila `DEBUG=False` (lingkungan production), perintah otomatis menolak berjalan dengan `CommandError`.
   - Apabila username (`admin`, `organizer`, `peserta`) sudah ada di database, perintah **tidak akan pernah menimpa password** akun yang sudah ada.
3. **Proteksi CSRF**: Seluruh perubahan data (login, logout, registrasi, CRUD event, pendaftaran event, persetujuan admin, CRUD galeri, dan pengiriman pesan kontak) wajib menggunakan metode `POST` lengkap dengan `{% csrf_token %}`.
