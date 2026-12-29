from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from events.models import Event, Kategori, Pendaftaran
from gallery.models import Galeri
from .models import Notifikasi


def home_view(request):
    """Halaman Beranda EventKita.id dengan data dinamis dari database."""
    kategori_list = Kategori.objects.annotate(
        jumlah_event=Count('events', filter=Q(events__status=Event.STATUS_APPROVED))
    ).order_by('urutan', 'nama')

    # Maksimal tiga event unggulan yang telah disetujui dari database
    featured_events = (
        Event.objects.filter(status=Event.STATUS_APPROVED)
        .select_related('kategori', 'penyelenggara')
        .order_by('-is_featured', 'tanggal_event', '-created_at')[:3]
    )

    stats = {
        'total_event': Event.objects.filter(status=Event.STATUS_APPROVED).count(),
        'total_kategori': Kategori.objects.count(),
        'total_peserta_terdaftar': Pendaftaran.objects.filter(
            status__in=[Pendaftaran.STATUS_TERDAFTAR, Pendaftaran.STATUS_HADIR]
        ).count(),
        'total_galeri': Galeri.objects.count(),
    }

    galeri_cuplikan = (
        Galeri.objects.select_related('event', 'diunggah_oleh')
        .order_by('-created_at')[:3]
    )

    keunggulan_list = [
        {
            'kode': '01',
            'judul': 'Informasi Event Terpusat & Terverifikasi',
            'deskripsi': (
                'Seluruh publikasi seminar, workshop, dan kompetisi kampus ditinjau oleh '
                'Admin sehingga informasi jadwal serta kuota selalu akurat.'
            ),
        },
        {
            'kode': '02',
            'judul': 'Pendaftaran Cepat & Kuota Real-Time',
            'deskripsi': (
                'Sistem memvalidasi kapasitas dan batas waktu pendaftaran secara otomatis '
                'dengan transaksi database yang mencegah pendaftaran ganda.'
            ),
        },
        {
            'kode': '03',
            'judul': 'Dashboard Terpisah Sesuai Peran',
            'deskripsi': (
                'Admin, Organizer, dan Participant memiliki ruang kerja masing-masing untuk '
                'mengelola kegiatan, memantau pendaftar, dan melihat riwayat tiket.'
            ),
        },
        {
            'kode': '04',
            'judul': 'Arsip Galeri Dokumentasi Kegiatan',
            'deskripsi': (
                'Penyelenggara dapat mendokumentasikan kegiatan kampus secara terstruktur '
                'sebagai portofolio akademik dan kemahasiswaan.'
            ),
        },
    ]

    langkah_mengikuti = [
        {
            'langkah': '1',
            'judul': 'Buat Akun Peserta',
            'deskripsi': 'Registrasi akun Participant menggunakan identitas dan email aktif Anda.',
        },
        {
            'langkah': '2',
            'judul': 'Jelajahi & Filter Event',
            'deskripsi': 'Cari kegiatan berdasarkan kata kunci atau filter kategori Seminar, Workshop, dan Kompetisi.',
        },
        {
            'langkah': '3',
            'judul': 'Daftar Sebelum Kuota Penuh',
            'deskripsi': 'Klik tombol Daftar Event pada halaman detail kegiatan selama pendaftaran masih dibuka.',
        },
        {
            'langkah': '4',
            'judul': 'Pantau Kode Tiket di Dashboard',
            'deskripsi': 'Simpan kode pendaftaran unik Anda dan pantau riwayat keikutsertaan melalui Dashboard Peserta.',
        },
    ]

    context = {
        'kategori_list': kategori_list,
        'featured_events': featured_events,
        'stats': stats,
        'galeri_cuplikan': galeri_cuplikan,
        'keunggulan_list': keunggulan_list,
        'langkah_mengikuti': langkah_mengikuti,
    }
    return render(request, 'core/home.html', context)


def about_view(request):
    """Halaman Tentang Kami EventKita.id."""
    misi_list = [
        'Menyediakan pusat informasi kegiatan akademik dan kemahasiswaan yang mudah diakses dari berbagai perangkat.',
        'Mempermudah organisasi mahasiswa dan unit kampus dalam mempublikasikan serta mengelola pendaftaran peserta.',
        'Menghadirkan proses kurasi dan verifikasi kegiatan yang transparan antara penyelenggara dan pengelola kampus.',
        'Mendokumentasikan rekam jejak kegiatan kampus melalui galeri terintegrasi.',
    ]

    tujuan_list = [
        {
            'judul': 'Efisiensi Publikasi Kampus',
            'deskripsi': 'Mengurangi penyebaran informasi event yang terpecah di berbagai kanal pesan instan.',
        },
        {
            'judul': 'Transparansi Kuota & Jadwal',
            'deskripsi': 'Memberikan kepastian ketersediaan kursi, lokasi pelaksanaan, dan batas akhir pendaftaran.',
        },
        {
            'judul': 'Penguatan Portofolio Mahasiswa',
            'deskripsi': 'Mendorong partisipasi aktif mahasiswa dalam seminar ilmiah, pelatihan teknis, dan kompetisi inovatif.',
        },
    ]

    tim_profil = [
        {
            'inisial': 'PM',
            'avatar_static': 'images/team-1.svg',
            'nama': 'Koordinator Produk & Arsitektur Sistem',
            'peran': 'Perancang Sistem & Backend Django',
            'deskripsi': 'Merancang struktur MVT, skema database relasional, serta keamanan autentikasi dan hak akses.',
        },
        {
            'inisial': 'UI',
            'avatar_static': 'images/team-2.svg',
            'nama': 'Pengembang Antarmuka & Pengalaman Pengguna',
            'peran': 'Frontend HTML, CSS & Interaksi JavaScript',
            'deskripsi': 'Membangun tata letak responsif, konsistensi komponen antarmuka, dan aksesibilitas lintas perangkat.',
        },
        {
            'inisial': 'QA',
            'avatar_static': 'images/team-3.svg',
            'nama': 'Penjaminan Mutu & Dokumentasi Teknis',
            'peran': 'Pengujian Sistem & Kesiapan Deployment',
            'deskripsi': 'Menguji alur CRUD, validasi transaksi pendaftaran, serta menyiapkan panduan hosting produksi.',
        },
    ]

    keunggulan_platform = [
        'Arsitektur Django MVT modular dengan pemisahan enam aplikasi fungsional.',
        'Kontrol akses berbasis peran (Role-Based Access Control) untuk Admin, Organizer, dan Participant.',
        'Pencegahan pendaftaran ganda menggunakan UniqueConstraint dan transaksi atomik database.',
        'Antarmuka responsif minimalis dengan struktur aset STATIC dan MEDIA yang siap dikembangkan.',
    ]

    context = {
        'misi_list': misi_list,
        'tujuan_list': tujuan_list,
        'tim_profil': tim_profil,
        'keunggulan_platform': keunggulan_platform,
    }
    return render(request, 'core/about.html', context)


@login_required
def notifikasi_list_view(request):
    """Menampilkan daftar seluruh pemberitahuan milik pengguna yang sedang login."""
    qs = Notifikasi.objects.filter(user=request.user).order_by('-created_at')
    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'core/notifikasi_list.html', {'page_obj': page_obj})


@login_required
@require_POST
def notifikasi_baca_view(request, pk):
    """Menandai satu notifikasi sudah dibaca lalu mengarahkan ke tautan terkait bila aman."""
    notif = get_object_or_404(Notifikasi, pk=pk, user=request.user)
    if not notif.sudah_dibaca:
        notif.sudah_dibaca = True
        notif.save(update_fields=['sudah_dibaca'])
    if notif.tautan and notif.tautan.startswith('/'):
        return redirect(notif.tautan)
    return redirect('core:notifikasi_list')


@login_required
@require_POST
def notifikasi_baca_semua_view(request):
    """Menandai seluruh notifikasi pengguna sebagai sudah dibaca."""
    updated = Notifikasi.objects.filter(user=request.user, sudah_dibaca=False).update(
        sudah_dibaca=True
    )
    if updated:
        messages.success(request, f'{updated} notifikasi telah ditandai sudah dibaca.')
    return redirect('core:notifikasi_list')


def custom_permission_denied_view(request, exception=None):
    """Handler HTTP 403 ketika hak akses pengguna tidak mencukupi."""
    return render(request, '403.html', {'exception': exception}, status=403)


def custom_page_not_found_view(request, exception=None):
    """Handler HTTP 404 ketika halaman tidak ditemukan."""
    return render(request, '404.html', status=404)
