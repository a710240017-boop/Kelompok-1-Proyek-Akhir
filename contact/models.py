from django.conf import settings
from django.db import models


class PesanKontak(models.Model):
    """Model penyimpanan pesan kontak dari pengunjung maupun pengguna."""

    nama = models.CharField(max_length=120, verbose_name='Nama Lengkap')
    email = models.EmailField(verbose_name='Alamat Email')
    subjek = models.CharField(max_length=200, verbose_name='Subjek Pesan')
    pesan = models.TextField(verbose_name='Isi Pesan')
    pengirim = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pesan_kontak_list',
        verbose_name='Akun Pengirim (Jika Login)',
    )
    sudah_dibaca = models.BooleanField(default=False, verbose_name='Sudah Dibaca')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Waktu Dikirim')

    class Meta:
        verbose_name = 'Pesan Kontak'
        verbose_name_plural = 'Pesan Kontak'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.nama} - {self.subjek}'
