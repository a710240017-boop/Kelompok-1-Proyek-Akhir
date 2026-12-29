# Dokumentasi Arsitektur Django MVT & Alur Kerja Aplikasi

Proyek **EventKita.id** menerapkan pola arsitektur **MVT (Model - View - Template)** bawaan Django dengan pemisahan ke dalam **6 aplikasi modular** (`core`, `accounts`, `events`, `gallery`, `contact`, `dashboard`).

---

## 1. Diagram Alur MVT pada EventKita.id

```mermaid
flowchart LR
    Browser["Browser Pengguna"] -->|"HTTP Request (GET/POST + CSRF)"| URLs["URL Dispatcher (urls.py)"]
    URLs --> Views["View & Pemeriksaan Hak Akses (views.py)"]
    Views <-->|"Validasi Input"| Forms["Django Forms / ModelForm (forms.py)"]
    Views <-->|"Query / Transaksi Atomik"| Models["Django ORM Models (models.py)"]
    Models <-->|"SQL"| SQLite[("Database SQLite (db.sqlite3)")]
    Views -->|"Context Data + Messages"| Templates["Django Templates (templates/*.html)"]
    Templates -->|"HTML + Static CSS/JS"| Browser
```

### Peran Tiap Lapisan MVT
1. **Model (`models.py`)**:
   - Mendefinisikan struktur tabel database SQLite, relasi (`OneToOneField`, `ForeignKey`), batasan integritas (`UniqueConstraint`), serta properti logika domain (misalnya `sisa_kuota`, `is_pendaftaran_dibuka`, `effective_role`).
2. **View (`views.py` & `forms.py`)**:
   - Menerima `HttpRequest`, memeriksa autentikasi (`@login_required`) dan peran (`@admin_required`, `@organizer_or_admin_required`, dll.), memvalidasi input melalui `Form`/`ModelForm`, menjalankan transaksi database, lalu mengirim data konteks ke template.
3. **Template (`templates/*.html`, `static/css/style.css`, `static/js/main.js`)**:
   - Merender antarmuka HTML berbahasa Indonesia yang konsisten melalui pewarisan template (`{% extends 'base.html' %}`), komponen parsial (`navbar`, `footer`, `messages`, `pagination`), serta placeholder rapi apabila aset gambar belum tersedia.

---

## 2. Alur Kerja Fitur Utama

### A. Alur Pengajuan & Persetujuan Event
1. **Organizer** membuka `/events/buat/` dan mengisi `EventForm`.
2. Sistem memvalidasi kapasitas, rentang jam pelaksanaan, serta batas akhir pendaftaran.
3. Event baru otomatis disimpan dengan status `pending` (*Menunggu Persetujuan*) dan belum ditampilkan di halaman publik `/events/`.
4. Sistem mengirim `Notifikasi` ke seluruh akun **Admin**.
5. **Admin** membuka `/dashboard/admin/`, meninjau pengajuan, lalu memilih **Setujui** atau **Tolak** disertai catatan peninjauan.
6. Jika disetujui (`status='approved'`), event langsung muncul di Beranda/Daftar Event dan Organizer menerima notifikasi persetujuan.

### B. Alur Sistem Pendaftaran Peserta Event
1. Pengunjung membuka halaman detail event `/events/<slug>/`. Jika belum login, tombol mengarahkan ke `/accounts/login/?next=...`.
2. Akun **Participant** menekan tombol **Daftar Event Sekarang** (metode `POST` dengan `{% csrf_token %}`).
3. View `event_register_view` membuka blok `with transaction.atomic():` dan mengunci baris event menggunakan `Event.objects.select_for_update()`.
4. Sistem memeriksa secara berurutan:
   - Apakah `event.status == 'approved'`?
   - Apakah peserta sudah terdaftar sebelumnya pada event ini?
   - Apakah waktu saat ini masih sebelum `event.batas_pendaftaran`?
   - Apakah jumlah pendaftar aktif masih di bawah `event.kapasitas`?
5. Jika seluruh syarat terpenuhi, data `Pendaftaran` dibuat dengan `kode_tiket` unik (`EK-YYYY-XXXXXX`), `Notifikasi` dikirim ke peserta & penyelenggara, pesan sukses ditampilkan melalui Django Messages, dan riwayat langsung muncul di `/dashboard/participant/`.

### C. Alur Galeri & Sistem Placeholder
1. Setiap entri `Galeri` maupun `Event` menyimpan referensi opsional ke file gambar pada folder `media/`.
2. Template memeriksa keberadaan file (`{% if item.foto %}` / `{% if event.poster %}`):
   - Jika belum ada foto yang diunggah, sistem merender komponen `.media-placeholder` yang rapi dan konsisten.
   - Jika Organizer atau Admin mengunggah foto melalui formulir CRUD Galeri/Event, foto disajikan dari `MEDIA_URL` dan tetap dapat diganti atau dihapus kembali ke mode placeholder.
