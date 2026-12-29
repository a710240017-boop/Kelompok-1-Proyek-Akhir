# Panduan Lengkap Upload GitHub & Hosting PythonAnywhere (Sesuai LKM)

Dokumen ini memandu pemenuhan **Bagian Output LKM Proyek Akhir Pemrograman Web**:
- **Output 1:** *Source code project Django (Link GitHub)*
- **Output 4:** *Link domain di PythonAnywhere (menjadi nilai tambah)* — format `https://username.pythonanywhere.com`

---

## Tahap 1 — Upload Source Code ke GitHub (Output LKM No. 1)

Proyek ini sudah memiliki file `.gitignore` sehingga file sensitif/lokal (`.env`, `db.sqlite3`, `venv/`, `staticfiles/`, isi unggahan `media/`) **tidak akan ikut terunggah** ke repositori publik.

1. Buat akun atau masuk ke **GitHub**, lalu klik **New repository**:
   - **Repository name**: `eventkita-id` (atau nama sesuai kelompok)
   - **Visibility**: **Public** (agar dosen pengampu dapat membuka link GitHub pada LKM dan agar mudah di-*clone* di PythonAnywhere)
   - **Jangan** centang *Add a README file* / *.gitignore* (karena sudah ada di folder proyek).
2. Buka **PowerShell / Terminal** di folder proyek (`tugas pemweb 222222`), lalu jalankan perintah berikut:
   ```powershell
   git init
   git add .
   git commit -m "Proyek Akhir Pemrograman Web - EventKita.id"
   git branch -M main
   git remote add origin https://github.com/USERNAME_GITHUB/eventkita-id.git
   git push -u origin main
   ```
   *(Ganti `USERNAME_GITHUB` dengan username GitHub Anda).*
3. Salin URL repositori `https://github.com/USERNAME_GITHUB/eventkita-id` ke kolom **Output 1. Source code project Django (Link Github)** pada dokumen LKM.

---

## Tahap 2 — Hosting Gratis di PythonAnywhere (Output LKM No. 4)

### Langkah 1: Buat Akun Beginner (Gratis) di PythonAnywhere
1. Daftar akun **Beginner (Free)** di https://www.pythonanywhere.com/.
   - **Tips nama domain:** Username yang Anda pilih akan menjadi domain website Anda: `https://USERNAME_ANDA.pythonanywhere.com` (misalnya username `eventkitakelompok1` menghasilkan `https://eventkitakelompok1.pythonanywhere.com`).
2. *(Opsional untuk akun lama)* Pastikan **Account -> System image** menggunakan image terbaru (`haggis` atau `innit`) agar mendukung Python 3.10+ dan SQLite modern untuk Django 5.1.

---

### Langkah 2: Clone Project & Setup Virtualenv di Bash Console
1. Di dashboard PythonAnywhere, buka menu **Consoles** -> klik **Bash**.
2. Jalankan perintah berikut satu per satu (ganti URL GitHub dengan milik Anda):
   ```bash
   git clone https://github.com/USERNAME_GITHUB/eventkita-id.git ~/eventkita
   cd ~/eventkita
   python3.10 -m venv ~/.virtualenvs/eventkita-venv
   source ~/.virtualenvs/eventkita-venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

---

### Langkah 3: Konfigurasi File `.env` Production (`DEBUG=False`)
Masih di **Bash Console** (dalam kondisi `(eventkita-venv)` aktif di `~/eventkita`):

1. Buat `SECRET_KEY` acak khusus production:
   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```
   Salin baris kode acak yang muncul di layar.
2. Buat file `.env` menggunakan editor `nano`:
   ```bash
   nano ~/eventkita/.env
   ```
3. Isi dengan konfigurasi berikut (ganti `USERNAME_PA` dengan username PythonAnywhere Anda, huruf kecil semua):
   ```env
   DJANGO_SECRET_KEY=tempelkan-secret-key-acak-hasil-langkah-1
   DJANGO_DEBUG=False
   DJANGO_ALLOWED_HOSTS=USERNAME_PA.pythonanywhere.com
   DJANGO_CSRF_TRUSTED_ORIGINS=https://USERNAME_PA.pythonanywhere.com
   ```
4. Simpan di `nano`: tekan `Ctrl + O`, tekan `Enter`, lalu keluar dengan `Ctrl + X`.

> **Catatan Keamanan Sesuai Ketentuan:** Pada hosting publik, wajib menggunakan `DJANGO_DEBUG=False` dan **jangan** menjalankan perintah `setup_demo`.

---

### Langkah 4: Migrasi Database SQLite, Isi Data Awal, Collectstatic, & Buat Akun Admin Resmi
Masih di **Bash Console**:
```bash
cd ~/eventkita
python manage.py migrate
python manage.py seed_data
python manage.py collectstatic --noinput
python manage.py createsuperuser
```
- Saat `createsuperuser`, masukkan username admin resmi kelompok Anda, email, dan password yang kuat (minimal 8 karakter kombinasi huruf, angka, dan simbol).
- Perintah `seed_data` akan otomatis membuat 3 kategori (*Seminar*, *Workshop*, *Kompetisi*) beserta 3 event contoh dan 3 galeri placeholder tanpa membuat akun demo.

---

### Langkah 5: Konfigurasi Menu Web & File WSGI
1. Buka tab **Web** di bagian atas halaman PythonAnywhere (buka di tab browser baru).
2. Klik **Add a new web app** -> klik **Next** -> pilih **Manual configuration** *(JANGAN pilih menu otomatis "Django", karena proyek sudah kita siapkan di `~/eventkita`)* -> pilih **Python 3.10** -> klik **Next**.
3. Di halaman konfigurasi **Web**, atur bagian **Code**:
   - **Source code:** `/home/USERNAME_PA/eventkita`
   - **Working directory:** `/home/USERNAME_PA/eventkita`
4. Atur bagian **Virtualenv**:
   - Klik *Enter path to a virtualenv*, isi dengan:
     `/home/USERNAME_PA/.virtualenvs/eventkita-venv`
5. Klik link **WSGI configuration file** (mis. `/var/www/username_pa_pythonanywhere_com_wsgi.py`).
   - **Hapus seluruh isi bawaan** file tersebut, lalu tempelkan kode berikut (sesuai template `pythonanywhere_wsgi.py`, ganti `USERNAME_PA` dengan username PythonAnywhere Anda):
   ```python
   import os
   import sys
   from pathlib import Path
   from dotenv import load_dotenv

   PROJECT_PATH = Path('/home/USERNAME_PA/eventkita')
   if str(PROJECT_PATH) not in sys.path:
       sys.path.insert(0, str(PROJECT_PATH))

   load_dotenv(PROJECT_PATH / '.env')
   os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eventkita.settings')

   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```
   - Klik tombol hijau **Save** di kanan atas editor WSGI, lalu kembali ke tab **Web**.

---

### Langkah 6: Konfigurasi Static Files & Media Files (Ketentuan B.5 LKM)
Masih di tab **Web**, gulir ke bagian **Static files** agar CSS, JavaScript, dan unggahan gambar (`MEDIA`) tampil sempurna saat `DEBUG=False`:

| URL | Directory |
| :--- | :--- |
| `/static/` | `/home/USERNAME_PA/eventkita/staticfiles` |
| `/media/` | `/home/USERNAME_PA/eventkita/media` |

---

### Langkah 7: Aktifkan HTTPS & Reload Aplikasi
1. Gulir ke bagian **Security** di tab **Web**, ubah **Force HTTPS** menjadi **Enabled**.
2. Gulir kembali ke paling atas tab **Web**, lalu klik tombol hijau besar **Reload USERNAME_PA.pythonanywhere.com**.
3. Buka `https://USERNAME_PA.pythonanywhere.com` di browser!

---

## Tahap 3 — Pengecekan Akhir Sebelum Mengisi Dokumen LKM

Pastikan lima hal berikut sudah diuji di domain `https://USERNAME_PA.pythonanywhere.com`:
1. CSS (warna biru `#2563EB` & gradasi cyan) dan JavaScript menu responsif tampil rapi (menandakan `/static/` berhasil).
2. Halaman Beranda, Tentang Kami, Daftar Event (Search + Filter + Pagination), Detail Event, Galeri, dan Kontak dapat diakses lancar.
3. Login menggunakan akun Superuser yang Anda buat pada Langkah 4 berhasil masuk ke `/dashboard/admin/` dan `/admin/`.
4. Uji registrasi 1 akun **Organizer** (ajukan event -> setujui lewat Admin -> unggah 1 gambar galeri untuk memastikan `/media/` berjalan) dan 1 akun **Participant** (daftar ke event tersebut -> cek kode tiket di `/dashboard/participant/`).
5. Salin link `https://USERNAME_PA.pythonanywhere.com` ke kolom **Output 4. Link domain di PythonAnywhere** pada LKM!

---

## Troubleshooting Cepat di PythonAnywhere

- **Muncul `DisallowedHost at /`**: Periksa file `~/eventkita/.env`, pastikan `DJANGO_ALLOWED_HOSTS=USERNAME_PA.pythonanywhere.com` persis sama tanpa `https://` dan tanpa garis miring `/`, lalu klik **Reload** di tab Web.
- **Tampilan tanpa warna / CSS tidak termuat**: Pastikan sudah menjalankan `python manage.py collectstatic --noinput` dan path `/static/` mengarah ke `/home/USERNAME_PA/eventkita/staticfiles` (bukan `/static`), lalu klik **Reload**.
- **Muncul `CSRF verification failed` saat Login/Register**: Pastikan `DJANGO_CSRF_TRUSTED_ORIGINS=https://USERNAME_PA.pythonanywhere.com` (diawali `https://`) sudah tertulis di `~/eventkita/.env`, lalu klik **Reload**.
- **Melihat detail error jika halaman 500**: Buka tab **Web** -> bagian **Log files** -> klik **Error log** dan baca baris paling bawah.
