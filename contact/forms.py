from django import forms
from django.core.exceptions import ValidationError
from accounts.forms import StyledFormMixin
from .models import PesanKontak


class PesanKontakForm(StyledFormMixin, forms.ModelForm):
    """Formulir pengiriman pesan kontak pengunjung ke database."""

    class Meta:
        model = PesanKontak
        fields = ('nama', 'email', 'subjek', 'pesan')
        widgets = {
            'nama': forms.TextInput(attrs={'placeholder': 'Masukkan nama lengkap Anda'}),
            'email': forms.EmailInput(attrs={'placeholder': 'nama@email.com'}),
            'subjek': forms.TextInput(
                attrs={'placeholder': 'Contoh: Pertanyaan Kerja Sama Publikasi Event'}
            ),
            'pesan': forms.Textarea(
                attrs={'rows': 5, 'placeholder': 'Tuliskan pesan, masukan, atau pertanyaan Anda secara jelas...'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styling()

    def clean_nama(self):
        nama = (self.cleaned_data.get('nama') or '').strip()
        if len(nama) < 2:
            raise ValidationError('Nama lengkap minimal terdiri dari 2 karakter.')
        return nama

    def clean_subjek(self):
        subjek = (self.cleaned_data.get('subjek') or '').strip()
        if len(subjek) < 4:
            raise ValidationError('Subjek pesan minimal terdiri dari 4 karakter.')
        return subjek

    def clean_pesan(self):
        pesan = (self.cleaned_data.get('pesan') or '').strip()
        if len(pesan) < 10:
            raise ValidationError('Isi pesan minimal terdiri dari 10 karakter.')
        return pesan
