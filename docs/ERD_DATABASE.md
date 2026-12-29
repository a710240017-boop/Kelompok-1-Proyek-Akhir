# Entity Relationship Diagram (ERD) — EventKita.id

Dokumen ini menjelaskan rancangan basis data relasional **SQLite** menggunakan **Django ORM** pada proyek **EventKita.id** dengan total **8 model utama**.

---

## 1. Diagram ERD (Mermaid)

```mermaid
erDiagram
    USER ||--|| PROFILE : "memiliki (OneToOne)"
    USER ||--o{ EVENT : "menyelenggarakan (FK)"
    USER ||--o{ PENDAFTARAN : "mendaftar_sebagai_peserta (FK)"
    USER ||--o{ GALERI : "mengunggah (FK)"
    USER ||--o{ PESAN_KONTAK : "mengirim_opsional (FK)"
    USER ||--o{ NOTIFIKASI : "menerima (FK)"

    KATEGORI ||--o{ EVENT : "mengelompokkan (FK PROTECT)"
    EVENT ||--o{ PENDAFTARAN : "memuat_peserta (FK CASCADE)"
    EVENT ||--o{ GALERI : "didokumentasikan_pada (FK SET_NULL)"

    USER {
        int id PK
        string username UK
        string password
        string first_name
        string last_name
        string email
        boolean is_staff
        boolean is_superuser
        boolean is_active
        datetime date_joined
    }

    PROFILE {
        bigint id PK
        int user_id FK,UK
        string role "admin | organizer | participant"
        string institusi
        string nim_nip
        string no_telepon
        text bio
        string foto_profil
        datetime created_at
        datetime updated_at
    }

    KATEGORI {
        bigint id PK
        string nama UK
        string slug UK
        text deskripsi
        smallint urutan
        datetime created_at
    }

    EVENT {
        bigint id PK
        string judul
        string slug UK
        bigint kategori_id FK
        int penyelenggara_id FK
        string nama_penyelenggara
        string deskripsi_singkat
        text deskripsi
        date tanggal_event
        time waktu_mulai
        time waktu_selesai
        datetime batas_pendaftaran
        string lokasi
        int kapasitas
        string poster
        string status "pending | approved | rejected"
        text catatan_admin
        boolean is_featured
        boolean is_demo
        datetime created_at
        datetime updated_at
    }

    PENDAFTARAN {
        bigint id PK
        bigint event_id FK "UniqueConstraint(event, peserta)"
        int peserta_id FK "UniqueConstraint(event, peserta)"
        string kode_tiket UK
        string status "terdaftar | hadir | dibatalkan"
        string motivasi
        datetime tanggal_daftar
    }

    GALERI {
        bigint id PK
        string judul
        text keterangan
        string foto
        bigint event_id FK
        int diunggah_oleh_id FK
        boolean is_demo
        datetime created_at
        datetime updated_at
    }

    PESAN_KONTAK {
        bigint id PK
        string nama
        string email
        string subjek
        text pesan
        int pengirim_id FK
        boolean sudah_dibaca
        datetime created_at
    }

    NOTIFIKASI {
        bigint id PK
        int user_id FK
        string judul
        text pesan
        string tipe "info | success | warning | danger"
        string tautan
        boolean sudah_dibaca
        datetime created_at
    }
```

---

## 2. Ringkasan Delapan Model & Relasi

| No | Model | Aplikasi | Jenis Relasi | Keterangan Fungsi |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `User` | `django.contrib.auth` | Tabel Induk Autentikasi | Menyimpan kredensial login, hash password, status aktif, dan superuser. |
| 2 | `Profile` | `accounts` | `OneToOneField(User)` | Menyimpan role (`admin`, `organizer`, `participant`), institusi, NIM/NIP, telepon, bio, dan foto profil. |
| 3 | `Kategori` | `events` | Induk dari `Event` | Klasifikasi kegiatan kampus (`Seminar`, `Workshop`, `Kompetisi`). |
| 4 | `Event` | `events` | `ForeignKey(Kategori)`, `ForeignKey(User)` | Data lengkap kegiatan kampus, kapasitas, batas daftar, dan status persetujuan Admin. |
| 5 | `Pendaftaran` | `events` | `ForeignKey(Event)`, `ForeignKey(User)` | Data pendaftaran peserta lengkap dengan kode tiket unik dan `UniqueConstraint(event, peserta)`. |
| 6 | `Galeri` | `gallery` | `ForeignKey(Event, null=True)`, `ForeignKey(User)` | Dokumentasi foto kegiatan kampus beserta judul dan keterangan. |
| 7 | `PesanKontak` | `contact` | `ForeignKey(User, null=True)` | Penyimpanan pesan formulir kontak dari pengunjung maupun pengguna terdaftar. |
| 8 | `Notifikasi` | `core` | `ForeignKey(User)` | Pemberitahuan internal terkait pendaftaran, persetujuan event, dan pesan masuk. |

---

## 3. Aturan Integritas Database

1. **`UniqueConstraint` Pendaftaran Ganda**:
   - Nama constraint: `unique_pendaftaran_event_peserta` pada kombinasi kolom `(event, peserta)` di model `Pendaftaran`.
   - Menjamin satu akun peserta tidak akan pernah tercatat dua kali pada event yang sama di level mesin database SQLite.
2. **Proteksi Penghapusan Kategori (`on_delete=models.PROTECT`)**:
   - Sebuah `Kategori` tidak dapat dihapus secara tidak sengaja selama masih memiliki `Event` yang terhubung.
3. **Sinkronisasi Otomatis `User` dan `Profile`**:
   - Signal `post_save` pada `accounts/signals.py` membuat baris `Profile` secara otomatis setiap kali objek `User` baru dibuat.
