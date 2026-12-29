from django.contrib import admin
from .models import Galeri


@admin.register(Galeri)
class GaleriAdmin(admin.ModelAdmin):
    list_display = ('judul', 'event', 'diunggah_oleh', 'has_foto', 'is_demo', 'created_at')
    search_fields = ('judul', 'keterangan', 'event__judul', 'diunggah_oleh__username')
    list_filter = ('is_demo', 'created_at', 'event__kategori')
    ordering = ('-created_at',)

    @admin.display(boolean=True, description='Foto Tersedia')
    def has_foto(self, obj):
        return bool(obj.foto)
