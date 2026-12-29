from django.conf import settings
from django.db import models


class Galeri(models.Model):
    """Model dokumentasi foto kegiatan di EventKita.id."""

    judul = models.CharField(max_length=150, verbose_name='Judul Dokumentasi')
    keterangan = models.TextField(verbose_name='Keterangan / Deskripsi')
    foto = models.ImageField(
        upload_to='gallery/',
        blank=True,
        null=True,
        verbose_name='File Foto (Kosongkan untuk Placeholder)',
    )
    event = models.ForeignKey(
        'events.Event',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='galeri_items',
        verbose_name='Event Terkait (Opsional)',
    )
    diunggah_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='galeri_uploads',
        verbose_name='Diunggah Oleh',
    )
    is_demo = models.BooleanField(
        default=False,
        verbose_name='Data Contoh / Demonstrasi',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Tanggal Unggah')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Diperbarui Pada')

    class Meta:
        verbose_name = 'Galeri Dokumentasi'
        verbose_name_plural = 'Galeri Dokumentasi'
        ordering = ['-created_at']

    def __str__(self):
        return self.judul
