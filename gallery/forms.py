from django import forms
from django.core.exceptions import ValidationError
from accounts.forms import StyledFormMixin
from accounts.models import get_user_role
from events.models import Event
from .models import Galeri


class GaleriForm(StyledFormMixin, forms.ModelForm):
    """Formulir tambah dan edit dokumentasi foto pada Galeri."""

    class Meta:
        model = Galeri
        fields = ('judul', 'event', 'keterangan', 'foto')
        widgets = {
            'judul': forms.TextInput(
                attrs={'placeholder': 'Contoh: Sesi Diskusi Panel Seminar Teknologi'}
            ),
            'keterangan': forms.Textarea(
                attrs={
                    'rows': 4,
                    'placeholder': 'Tuliskan keterangan kegiatan atau momen yang didokumentasikan...',
                }
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            role = get_user_role(user)
            if role == 'admin':
                self.fields['event'].queryset = Event.objects.all().order_by('-tanggal_event')
            else:
                self.fields['event'].queryset = Event.objects.filter(
                    penyelenggara=user
                ).order_by('-tanggal_event')
        self.fields['event'].empty_label = '-- Tanpa Kaitan Event Tertentu --'
        self._apply_styling()

    def clean_judul(self):
        judul = (self.cleaned_data.get('judul') or '').strip()
        if len(judul) < 4:
            raise ValidationError('Judul dokumentasi minimal 4 karakter.')
        return judul

    def clean_keterangan(self):
        keterangan = (self.cleaned_data.get('keterangan') or '').strip()
        if len(keterangan) < 10:
            raise ValidationError('Keterangan dokumentasi minimal 10 karakter.')
        return keterangan

    def clean_foto(self):
        foto = self.cleaned_data.get('foto')
        if foto and hasattr(foto, 'size') and foto.size > 3 * 1024 * 1024:
            raise ValidationError('Ukuran file foto galeri maksimal 3 MB.')
        return foto
