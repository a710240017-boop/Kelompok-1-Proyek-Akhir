import uuid
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class Kategori(models.Model):
    """Model kategori kegiatan kampus (Seminar, Workshop, Kompetisi, dll.)."""

    nama = models.CharField(max_length=100, unique=True, verbose_name='Nama Kategori')
    slug = models.SlugField(max_length=120, unique=True, blank=True, verbose_name='Slug')
    deskripsi = models.TextField(blank=True, verbose_name='Deskripsi Kategori')
    urutan = models.PositiveSmallIntegerField(default=0, verbose_name='Urutan Tampil')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Dibuat Pada')

    class Meta:
        verbose_name = 'Kategori Event'
        verbose_name_plural = 'Kategori Event'
        ordering = ['urutan', 'nama']

    def __str__(self):
        return self.nama

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.nama) or 'kategori'
            slug_candidate = base_slug
            counter = 1
            while Kategori.objects.filter(slug=slug_candidate).exclude(pk=self.pk).exists():
                counter += 1
                slug_candidate = f'{base_slug}-{counter}'
            self.slug = slug_candidate
        super().save(*args, **kwargs)


class Event(models.Model):
    """Model utama data kegiatan kampus di EventKita.id."""

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Menunggu Persetujuan'),
        (STATUS_APPROVED, 'Disetujui'),
        (STATUS_REJECTED, 'Ditolak'),
    ]

    judul = models.CharField(max_length=200, verbose_name='Judul Event')
    slug = models.SlugField(max_length=230, unique=True, blank=True, verbose_name='Slug URL')
    kategori = models.ForeignKey(
        Kategori,
        on_delete=models.PROTECT,
        related_name='events',
        verbose_name='Kategori',
    )
    penyelenggara = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='organized_events',
        verbose_name='Akun Penyelenggara',
    )
    nama_penyelenggara = models.CharField(
        max_length=150,
        verbose_name='Nama Penyelenggara / Organisasi',
        help_text='Contoh: Himpunan Mahasiswa Informatika / BEM Universitas',
    )
    deskripsi_singkat = models.CharField(
        max_length=300,
        verbose_name='Ringkasan Singkat',
    )
    deskripsi = models.TextField(verbose_name='Deskripsi Lengkap')
    tanggal_event = models.DateField(verbose_name='Tanggal Pelaksanaan')
    waktu_mulai = models.TimeField(verbose_name='Waktu Mulai')
    waktu_selesai = models.TimeField(verbose_name='Waktu Selesai')
    batas_pendaftaran = models.DateTimeField(verbose_name='Batas Akhir Pendaftaran')
    lokasi = models.CharField(max_length=200, verbose_name='Lokasi Kegiatan')
    kapasitas = models.PositiveIntegerField(verbose_name='Kapasitas Peserta')
    poster = models.ImageField(
        upload_to='events/',
        blank=True,
        null=True,
        verbose_name='Poster / Banner Event (Opsional)',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name='Status Persetujuan',
    )
    catatan_admin = models.TextField(
        blank=True,
        verbose_name='Catatan Peninjauan Admin',
    )
    is_featured = models.BooleanField(
        default=False,
        verbose_name='Tampilkan Sebagai Unggulan',
    )
    is_demo = models.BooleanField(
        default=False,
        verbose_name='Data Contoh / Demonstrasi',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Dibuat Pada')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Diperbarui Pada')

    class Meta:
        verbose_name = 'Event'
        verbose_name_plural = 'Event'
        ordering = ['tanggal_event', 'waktu_mulai', '-created_at']

    def __str__(self):
        return self.judul

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.judul)[:200] or 'event-kampus'
            slug_candidate = base_slug
            counter = 1
            while Event.objects.filter(slug=slug_candidate).exclude(pk=self.pk).exists():
                counter += 1
                slug_candidate = f'{base_slug}-{counter}'
            self.slug = slug_candidate
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('events:detail', kwargs={'slug': self.slug})

    @property
    def default_poster_static(self) -> str:
        kat_slug = (self.kategori.slug if self.kategori_id else '').lower()
        if 'workshop' in kat_slug:
            return 'images/event-workshop.svg'
        if 'kompetisi' in kat_slug:
            return 'images/event-kompetisi.svg'
        return 'images/event-seminar.svg'

    @property
    def jumlah_terdaftar(self) -> int:
        return self.pendaftaran_list.filter(
            status__in=[Pendaftaran.STATUS_TERDAFTAR, Pendaftaran.STATUS_HADIR]
        ).count()

    @property
    def sisa_kuota(self) -> int:
        return max(0, self.kapasitas - self.jumlah_terdaftar)

    @property
    def persentase_terisi(self) -> int:
        if self.kapasitas <= 0:
            return 100
        return min(100, int(round((self.jumlah_terdaftar / self.kapasitas) * 100)))

    @property
    def is_batas_lewat(self) -> bool:
        return timezone.now() > self.batas_pendaftaran

    @property
    def is_penuh(self) -> bool:
        return self.jumlah_terdaftar >= self.kapasitas

    @property
    def is_pendaftaran_dibuka(self) -> bool:
        return (
            self.status == self.STATUS_APPROVED
            and not self.is_batas_lewat
            and not self.is_penuh
        )

    @property
    def label_status_pendaftaran(self) -> str:
        if self.status == self.STATUS_PENDING:
            return 'Menunggu Persetujuan Admin'
        if self.status == self.STATUS_REJECTED:
            return 'Tidak Disetujui'
        if self.is_batas_lewat:
            return 'Pendaftaran Ditutup'
        if self.is_penuh:
            return 'Kuota Penuh'
        return 'Pendaftaran Dibuka'

    @property
    def badge_status_pendaftaran(self) -> str:
        if self.status == self.STATUS_PENDING:
            return 'warning'
        if self.status == self.STATUS_REJECTED:
            return 'danger'
        if self.is_batas_lewat:
            return 'muted'
        if self.is_penuh:
            return 'danger'
        return 'success'


class Pendaftaran(models.Model):
    """Model pendaftaran peserta pada sebuah event dengan pencegahan duplikasi."""

    STATUS_TERDAFTAR = 'terdaftar'
    STATUS_HADIR = 'hadir'
    STATUS_DIBATALKAN = 'dibatalkan'

    STATUS_CHOICES = [
        (STATUS_TERDAFTAR, 'Terdaftar'),
        (STATUS_HADIR, 'Hadir'),
        (STATUS_DIBATALKAN, 'Dibatalkan'),
    ]

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='pendaftaran_list',
        verbose_name='Event',
    )
    peserta = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='pendaftaran_event',
        verbose_name='Peserta',
    )
    kode_tiket = models.CharField(
        max_length=32,
        unique=True,
        blank=True,
        verbose_name='Kode Pendaftaran',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_TERDAFTAR,
        verbose_name='Status Keikutsertaan',
    )
    motivasi = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='Catatan / Harapan Mengikuti Event',
    )
    tanggal_daftar = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Waktu Pendaftaran',
    )

    class Meta:
        verbose_name = 'Pendaftaran Event'
        verbose_name_plural = 'Pendaftaran Event'
        ordering = ['-tanggal_daftar']
        constraints = [
            models.UniqueConstraint(
                fields=['event', 'peserta'],
                name='unique_pendaftaran_event_peserta',
            )
        ]

    def __str__(self):
        return f'{self.peserta.username} -> {self.event.judul} ({self.kode_tiket})'

    def save(self, *args, **kwargs):
        if not self.kode_tiket:
            year_str = timezone.now().strftime('%Y')
            while True:
                candidate = f'EK-{year_str}-{uuid.uuid4().hex[:6].upper()}'
                if not Pendaftaran.objects.filter(kode_tiket=candidate).exists():
                    self.kode_tiket = candidate
                    break
        super().save(*args, **kwargs)
