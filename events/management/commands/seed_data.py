from datetime import date, datetime, time
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import Profile, ensure_user_profile
from events.models import Event, Kategori
from gallery.models import Galeri

User = get_user_model()


class Command(BaseCommand):
    help = 'Mengisi data awal kategori, event demonstrasi, dan dokumentasi contoh secara idempoten.'

    def _get_demo_organizer(self):
        """
        Menggunakan akun 'organizer' jika sudah tersedia (mis. setelah setup_demo pada DEBUG=True).
        Jika belum tersedia, membuat akun sistem non-login dengan password tidak aktif
        (set_unusable_password) agar aman dijalankan pada lingkungan apa pun tanpa kredensial demo.
        """
        existing_organizer = User.objects.filter(username='organizer').first()
        if existing_organizer:
            profile = ensure_user_profile(existing_organizer)
            if profile.role != Profile.ROLE_ORGANIZER:
                profile.role = Profile.ROLE_ORGANIZER
                profile.save(update_fields=['role', 'updated_at'])
            return existing_organizer

        system_user, created = User.objects.get_or_create(
            username='sistem_penyelenggara',
            defaults={
                'first_name': 'Tim',
                'last_name': 'EventKita Kampus',
                'email': 'penyelenggara.contoh@eventkita.local',
                'is_active': True,
            },
        )
        if created:
            system_user.set_unusable_password()
            system_user.save()
        profile = ensure_user_profile(system_user)
        if profile.role != Profile.ROLE_ORGANIZER:
            profile.role = Profile.ROLE_ORGANIZER
            profile.institusi = 'Sekretariat Kegiatan Mahasiswa'
            profile.save(update_fields=['role', 'institusi', 'updated_at'])
        return system_user

    def handle(self, *args, **options):
        tz = timezone.get_current_timezone()

        kategori_specs = [
            {
                'slug': 'seminar',
                'nama': 'Seminar',
                'urutan': 1,
                'deskripsi': (
                    'Kegiatan pemaparan ilmiah, diskusi panel, dan berbagi wawasan bersama '
                    'akademisi serta praktisi industri.'
                ),
            },
            {
                'slug': 'workshop',
                'nama': 'Workshop',
                'urutan': 2,
                'deskripsi': (
                    'Pelatihan terapan berbasis praktik langsung untuk mengasah keterampilan '
                    'teknis dan profesional mahasiswa.'
                ),
            },
            {
                'slug': 'kompetisi',
                'nama': 'Kompetisi',
                'urutan': 3,
                'deskripsi': (
                    'Ajang perlombaan karya inovatif, pemecahan masalah, dan unjuk prestasi '
                    'mahasiswa lintas program studi.'
                ),
            },
        ]

        kategori_map = {}
        for item in kategori_specs:
            kat, created = Kategori.objects.update_or_create(
                slug=item['slug'],
                defaults={
                    'nama': item['nama'],
                    'urutan': item['urutan'],
                    'deskripsi': item['deskripsi'],
                },
            )
            kategori_map[item['slug']] = kat
            status_str = 'dibuat' if created else 'diperbarui'
            self.stdout.write(f'  - Kategori "{kat.nama}" ({status_str})')

        organizer = self._get_demo_organizer()

        event_specs = [
            {
                'slug': 'seminar-teknologi-digital-2027',
                'judul': 'Seminar Teknologi Digital 2027',
                'kategori': kategori_map['seminar'],
                'nama_penyelenggara': 'BEM Fakultas Ilmu Komputer (Data Contoh)',
                'deskripsi_singkat': (
                    '[DATA CONTOH / DEMONSTRASI] Seminar kampus membahas transformasi kecerdasan '
                    'buatan, keamanan siber, dan kesiapan karier digital mahasiswa.'
                ),
                'deskripsi': (
                    'CATATAN: Kegiatan ini merupakan DATA CONTOH / DEMONSTRASI untuk keperluan '
                    'simulasi sistem EventKita.id dan bukan merupakan jadwal kegiatan resmi kampus.\n\n'
                    'Seminar Teknologi Digital 2027 menghadirkan sesi diskusi interaktif mengenai '
                    'perkembangan arsitektur perangkat lunak modern, etika pemanfaatan kecerdasan '
                    'buatan di lingkungan akademik, serta peta kompetensi talenta teknologi masa depan.\n\n'
                    'Fasilitas peserta meliputi materi presentasi digital, sesi tanya jawab langsung '
                    'bersama narasumber, dan pencatatan kehadiran terintegrasi melalui dashboard peserta.'
                ),
                'tanggal_event': date(2027, 5, 15),
                'waktu_mulai': time(9, 0),
                'waktu_selesai': time(12, 0),
                'batas_pendaftaran': timezone.make_aware(datetime(2027, 5, 13, 23, 59), tz),
                'lokasi': 'Auditorium Utama Gedung Rektorat Lt. 3 (Simulasi Kampus)',
                'kapasitas': 200,
                'is_featured': True,
                'is_demo': True,
            },
            {
                'slug': 'workshop-web-development',
                'judul': 'Workshop Web Development',
                'kategori': kategori_map['workshop'],
                'nama_penyelenggara': 'Himpunan Mahasiswa Informatika (Data Contoh)',
                'deskripsi_singkat': (
                    '[DATA CONTOH / DEMONSTRASI] Pelatihan praktik membangun aplikasi web modern '
                    'berarsitektur MVT dengan Python, Django, HTML, CSS, dan JavaScript.'
                ),
                'deskripsi': (
                    'CATATAN: Kegiatan ini merupakan DATA CONTOH / DEMONSTRASI untuk keperluan '
                    'simulasi sistem EventKita.id dan bukan merupakan jadwal kegiatan resmi kampus.\n\n'
                    'Workshop Web Development dirancang bagi mahasiswa yang ingin mempraktikkan '
                    'pembuatan aplikasi web utuh mulai dari perancangan skema database relasional, '
                    'pengelolaan autentikasi pengguna, validasi formulir, hingga persiapan deployment.\n\n'
                    'Peserta diharapkan membawa perangkat laptop masing-masing dengan Python 3 '
                    'terpasang agar dapat mengikuti seluruh modul praktik secara optimal.'
                ),
                'tanggal_event': date(2027, 5, 22),
                'waktu_mulai': time(13, 0),
                'waktu_selesai': time(16, 30),
                'batas_pendaftaran': timezone.make_aware(datetime(2027, 5, 20, 23, 59), tz),
                'lokasi': 'Laboratorium Rekayasa Perangkat Lunak Gedung FIK Lt. 2 (Simulasi Kampus)',
                'kapasitas': 60,
                'is_featured': True,
                'is_demo': True,
            },
            {
                'slug': 'kompetisi-inovasi-mahasiswa',
                'judul': 'Kompetisi Inovasi Mahasiswa',
                'kategori': kategori_map['kompetisi'],
                'nama_penyelenggara': 'Unit Kegiatan Riset & Inovasi Kampus (Data Contoh)',
                'deskripsi_singkat': (
                    '[DATA CONTOH / DEMONSTRASI] Kompetisi perancangan solusi teknologi tepat guna '
                    'untuk mendukung kampus berkelanjutan dan layanan kemahasiswaan.'
                ),
                'deskripsi': (
                    'CATATAN: Kegiatan ini merupakan DATA CONTOH / DEMONSTRASI untuk keperluan '
                    'simulasi sistem EventKita.id dan bukan merupakan jadwal kegiatan resmi kampus.\n\n'
                    'Kompetisi Inovasi Mahasiswa mengajak mahasiswa lintas disiplin ilmu untuk '
                    'menyusun prototipe aplikasi atau sistem informasi yang menjawab permasalahan nyata '
                    'di lingkungan kampus dan masyarakat sekitar.\n\n'
                    'Setiap peserta yang terdaftar akan memperoleh panduan teknis penyusunan proposal, '
                    'jadwal sesi mentoring, serta akses pengumpulan karya pada babak seleksi.'
                ),
                'tanggal_event': date(2027, 6, 10),
                'waktu_mulai': time(8, 30),
                'waktu_selesai': time(17, 0),
                'batas_pendaftaran': timezone.make_aware(datetime(2027, 6, 5, 23, 59), tz),
                'lokasi': 'Hall Pusat Kegiatan Mahasiswa (PKM) Kampus Terpadu (Simulasi Kampus)',
                'kapasitas': 120,
                'is_featured': True,
                'is_demo': True,
            },
        ]

        seeded_events = {}
        for item in event_specs:
            existing = Event.objects.filter(slug=item['slug']).first()
            owner = existing.penyelenggara if existing else organizer
            if existing and existing.penyelenggara.username == 'sistem_penyelenggara' and organizer.username == 'organizer':
                owner = organizer

            ev, created = Event.objects.update_or_create(
                slug=item['slug'],
                defaults={
                    'judul': item['judul'],
                    'kategori': item['kategori'],
                    'penyelenggara': owner,
                    'nama_penyelenggara': item['nama_penyelenggara'],
                    'deskripsi_singkat': item['deskripsi_singkat'],
                    'deskripsi': item['deskripsi'],
                    'tanggal_event': item['tanggal_event'],
                    'waktu_mulai': item['waktu_mulai'],
                    'waktu_selesai': item['waktu_selesai'],
                    'batas_pendaftaran': item['batas_pendaftaran'],
                    'lokasi': item['lokasi'],
                    'kapasitas': item['kapasitas'],
                    'status': Event.STATUS_APPROVED,
                    'is_featured': item['is_featured'],
                    'is_demo': item['is_demo'],
                },
            )
            seeded_events[item['slug']] = ev
            status_str = 'dibuat' if created else 'diperbarui'
            self.stdout.write(f'  - Event contoh "{ev.judul}" ({status_str})')

        galeri_specs = [
            {
                'judul': 'Dokumentasi Sesi Diskusi Teknologi Kampus (Contoh)',
                'event': seeded_events['seminar-teknologi-digital-2027'],
                'keterangan': (
                    'Data contoh dokumentasi sesi pemaparan materi dan diskusi interaktif peserta '
                    'seminar. Area gambar menggunakan placeholder rapi hingga foto asli diunggah.'
                ),
            },
            {
                'judul': 'Dokumentasi Praktik Laboratorium Web Development (Contoh)',
                'event': seeded_events['workshop-web-development'],
                'keterangan': (
                    'Data contoh dokumentasi kegiatan workshop pemrograman web berbasis Django '
                    'di laboratorium komputer kampus.'
                ),
            },
            {
                'judul': 'Dokumentasi Presentasi Karya Inovasi Mahasiswa (Contoh)',
                'event': seeded_events['kompetisi-inovasi-mahasiswa'],
                'keterangan': (
                    'Data contoh dokumentasi sesi presentasi finalis kompetisi inovasi teknologi '
                    'antarprogram studi.'
                ),
            },
        ]

        for g_item in galeri_specs:
            gal, created = Galeri.objects.get_or_create(
                judul=g_item['judul'],
                is_demo=True,
                defaults={
                    'event': g_item['event'],
                    'keterangan': g_item['keterangan'],
                    'diunggah_oleh': organizer,
                },
            )
            if not created and gal.diunggah_oleh.username == 'sistem_penyelenggara' and organizer.username == 'organizer':
                gal.diunggah_oleh = organizer
                gal.save(update_fields=['diunggah_oleh', 'updated_at'])
            status_str = 'dibuat' if created else 'sudah tersedia'
            self.stdout.write(f'  - Galeri contoh "{gal.judul}" ({status_str})')

        self.stdout.write(self.style.SUCCESS('Seeding data awal EventKita.id selesai tanpa duplikasi.'))
