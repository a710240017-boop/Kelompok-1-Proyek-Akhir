from django.contrib import admin
from core.models import Notifikasi
from .models import Event, Kategori, Pendaftaran


@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    list_display = ('nama', 'slug', 'urutan', 'created_at')
    search_fields = ('nama', 'slug', 'deskripsi')
    list_filter = ('created_at',)
    ordering = ('urutan', 'nama')
    prepopulated_fields = {'slug': ('nama',)}


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'judul',
        'kategori',
        'nama_penyelenggara',
        'penyelenggara',
        'tanggal_event',
        'kapasitas',
        'status',
        'is_featured',
        'is_demo',
    )
    search_fields = (
        'judul',
        'deskripsi_singkat',
        'deskripsi',
        'lokasi',
        'nama_penyelenggara',
        'penyelenggara__username',
    )
    list_filter = ('status', 'kategori', 'is_featured', 'is_demo', 'tanggal_event', 'created_at')
    ordering = ('-created_at',)
    prepopulated_fields = {'slug': ('judul',)}
    actions = ('setujui_event_terpilih', 'tolak_event_terpilih')

    @admin.action(description='Setujui event yang dipilih')
    def setujui_event_terpilih(self, request, queryset):
        updated = 0
        for event in queryset:
            if event.status != Event.STATUS_APPROVED:
                event.status = Event.STATUS_APPROVED
                event.save(update_fields=['status', 'updated_at'])
                Notifikasi.kirim(
                    user=event.penyelenggara,
                    judul='Event Disetujui Admin',
                    pesan=f'Event "{event.judul}" telah disetujui dan kini tampil di daftar event publik.',
                    tipe=Notifikasi.TIPE_SUCCESS,
                    tautan=event.get_absolute_url(),
                )
                updated += 1
        self.message_user(request, f'{updated} event berhasil disetujui.')

    @admin.action(description='Tolak event yang dipilih')
    def tolak_event_terpilih(self, request, queryset):
        updated = 0
        for event in queryset:
            if event.status != Event.STATUS_REJECTED:
                event.status = Event.STATUS_REJECTED
                event.save(update_fields=['status', 'updated_at'])
                Notifikasi.kirim(
                    user=event.penyelenggara,
                    judul='Event Belum Disetujui',
                    pesan=f'Event "{event.judul}" belum dapat disetujui oleh Admin.',
                    tipe=Notifikasi.TIPE_WARNING,
                    tautan='/dashboard/organizer/',
                )
                updated += 1
        self.message_user(request, f'{updated} event ditandai ditolak.')


@admin.register(Pendaftaran)
class PendaftaranAdmin(admin.ModelAdmin):
    list_display = ('kode_tiket', 'event', 'peserta', 'status', 'tanggal_daftar')
    search_fields = (
        'kode_tiket',
        'event__judul',
        'peserta__username',
        'peserta__email',
        'peserta__first_name',
    )
    list_filter = ('status', 'tanggal_daftar', 'event__kategori')
    ordering = ('-tanggal_daftar',)
