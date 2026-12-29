from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import models
from django.db.models import Q


class Notifikasi(models.Model):
    """Model pemberitahuan internal untuk pengguna EventKita.id."""

    TIPE_INFO = 'info'
    TIPE_SUCCESS = 'success'
    TIPE_WARNING = 'warning'
    TIPE_DANGER = 'danger'

    TIPE_CHOICES = [
        (TIPE_INFO, 'Informasi'),
        (TIPE_SUCCESS, 'Berhasil'),
        (TIPE_WARNING, 'Peringatan'),
        (TIPE_DANGER, 'Penting'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifikasi_list',
        verbose_name='Penerima',
    )
    judul = models.CharField(max_length=160, verbose_name='Judul Notifikasi')
    pesan = models.TextField(verbose_name='Isi Notifikasi')
    tipe = models.CharField(
        max_length=20,
        choices=TIPE_CHOICES,
        default=TIPE_INFO,
        verbose_name='Tipe',
    )
    tautan = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='Tautan Tujuan',
    )
    sudah_dibaca = models.BooleanField(default=False, verbose_name='Sudah Dibaca')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Waktu Dibuat')

    class Meta:
        verbose_name = 'Notifikasi'
        verbose_name_plural = 'Notifikasi'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.judul}'

    @classmethod
    def kirim(cls, user, judul: str, pesan: str, tipe: str = TIPE_INFO, tautan: str = ''):
        """Membuat satu notifikasi untuk pengguna tertentu."""
        if not user or not getattr(user, 'pk', None):
            return None
        return cls.objects.create(
            user=user,
            judul=judul,
            pesan=pesan,
            tipe=tipe,
            tautan=tautan,
        )

    @classmethod
    def kirim_ke_admin(cls, judul: str, pesan: str, tipe: str = TIPE_INFO, tautan: str = ''):
        """Mengirim notifikasi ke seluruh akun Admin aktif."""
        User = get_user_model()
        admins = User.objects.filter(
            is_active=True
        ).filter(
            Q(is_superuser=True) | Q(profile__role='admin')
        ).distinct()
        items = [
            cls(user=admin_user, judul=judul, pesan=pesan, tipe=tipe, tautan=tautan)
            for admin_user in admins
        ]
        if items:
            cls.objects.bulk_create(items)
