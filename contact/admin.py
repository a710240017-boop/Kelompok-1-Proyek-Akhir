from django.contrib import admin
from .models import PesanKontak


@admin.register(PesanKontak)
class PesanKontakAdmin(admin.ModelAdmin):
    list_display = ('subjek', 'nama', 'email', 'sudah_dibaca', 'created_at')
    search_fields = ('nama', 'email', 'subjek', 'pesan')
    list_filter = ('sudah_dibaca', 'created_at')
    ordering = ('-created_at',)
    actions = ('tandai_sudah_dibaca',)

    @admin.action(description='Tandai pesan terpilih sebagai sudah dibaca')
    def tandai_sudah_dibaca(self, request, queryset):
        count = queryset.update(sudah_dibaca=True)
        self.message_user(request, f'{count} pesan ditandai sudah dibaca.')
