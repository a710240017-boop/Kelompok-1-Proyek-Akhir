from django.contrib import admin
from .models import Notifikasi

admin.site.site_header = 'Administrasi EventKita.id'
admin.site.site_title = 'Portal Admin EventKita.id'
admin.site.index_title = 'Pengelolaan Data Platform Informasi & Event Kampus'


@admin.register(Notifikasi)
class NotifikasiAdmin(admin.ModelAdmin):
    list_display = ('judul', 'user', 'tipe', 'sudah_dibaca', 'created_at')
    search_fields = ('judul', 'pesan', 'user__username', 'user__email')
    list_filter = ('tipe', 'sudah_dibaca', 'created_at')
    ordering = ('-created_at',)
