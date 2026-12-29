from django import forms
from django.core.exceptions import ValidationError
from accounts.forms import StyledFormMixin
from .models import Event, Kategori, Pendaftaran


class KategoriForm(StyledFormMixin, forms.ModelForm):
    """Formulir CRUD kategori event untuk Admin."""

    class Meta:
        model = Kategori
        fields = ('nama', 'deskripsi', 'urutan')
        widgets = {
            'nama': forms.TextInput(attrs={'placeholder': 'Contoh: Seminar Nasional'}),
            'deskripsi': forms.Textarea(
                attrs={'rows': 3, 'placeholder': 'Penjelasan singkat mengenai kategori kegiatan...'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styling()

    def clean_nama(self):
        nama = (self.cleaned_data.get('nama') or '').strip()
        if len(nama) < 3:
            raise ValidationError('Nama kategori minimal terdiri dari 3 karakter.')
        qs = Kategori.objects.filter(nama__iexact=nama).exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError('Kategori dengan nama tersebut sudah tersedia.')
        return nama


class EventForm(StyledFormMixin, forms.ModelForm):
    """Formulir pembuatan dan pembaruan Event dengan validasi lengkap."""

    class Meta:
        model = Event
        fields = (
            'judul',
            'kategori',
            'nama_penyelenggara',
            'deskripsi_singkat',
            'deskripsi',
            'tanggal_event',
            'waktu_mulai',
            'waktu_selesai',
            'batas_pendaftaran',
            'lokasi',
            'kapasitas',
            'poster',
            'is_featured',
        )
        widgets = {
            'judul': forms.TextInput(attrs={'placeholder': 'Contoh: Seminar Teknologi AI Kampus 2027'}),
            'nama_penyelenggara': forms.TextInput(
                attrs={'placeholder': 'Contoh: Himpunan Mahasiswa Teknik Informatika'}
            ),
            'deskripsi_singkat': forms.TextInput(
                attrs={'placeholder': 'Ringkasan singkat event dalam 1-2 kalimat (maks. 300 karakter)'}
            ),
            'deskripsi': forms.Textarea(
                attrs={
                    'rows': 6,
                    'placeholder': 'Jelaskan materi kegiatan, pembicara, manfaat, dan persyaratan peserta...',
                }
            ),
            'tanggal_event': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'waktu_mulai': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
            'waktu_selesai': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
            'batas_pendaftaran': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'},
            ),
            'lokasi': forms.TextInput(
                attrs={'placeholder': 'Contoh: Auditorium Gedung Utama Lt. 3 / Hybrid'}
            ),
            'kapasitas': forms.NumberInput(attrs={'min': 1, 'placeholder': 'Contoh: 100'}),
        }

    def __init__(self, *args, user_role='organizer', **kwargs):
        super().__init__(*args, **kwargs)
        self.user_role = user_role
        self.fields['batas_pendaftaran'].input_formats = [
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
        ]
        if user_role != 'admin':
            self.fields.pop('is_featured', None)
        self._apply_styling()

    def clean_judul(self):
        judul = (self.cleaned_data.get('judul') or '').strip()
        if len(judul) < 5:
            raise ValidationError('Judul event minimal harus terdiri dari 5 karakter.')
        return judul

    def clean_kapasitas(self):
        kapasitas = self.cleaned_data.get('kapasitas')
        if kapasitas is None or kapasitas < 1:
            raise ValidationError('Kapasitas peserta minimal adalah 1 orang.')
        if self.instance and self.instance.pk:
            terdaftar = self.instance.jumlah_terdaftar
            if kapasitas < terdaftar:
                raise ValidationError(
                    f'Kapasitas tidak boleh lebih kecil dari jumlah peserta yang sudah terdaftar ({terdaftar} orang).'
                )
        return kapasitas

    def clean_poster(self):
        poster = self.cleaned_data.get('poster')
        if poster and hasattr(poster, 'size') and poster.size > 3 * 1024 * 1024:
            raise ValidationError('Ukuran file poster maksimal 3 MB.')
        return poster

    def clean(self):
        cleaned_data = super().clean()
        tanggal_event = cleaned_data.get('tanggal_event')
        waktu_mulai = cleaned_data.get('waktu_mulai')
        waktu_selesai = cleaned_data.get('waktu_selesai')
        batas_pendaftaran = cleaned_data.get('batas_pendaftaran')

        if waktu_mulai and waktu_selesai and waktu_selesai <= waktu_mulai:
            self.add_error('waktu_selesai', 'Waktu selesai harus lebih akhir daripada waktu mulai.')

        if tanggal_event and batas_pendaftaran:
            if batas_pendaftaran.date() > tanggal_event:
                self.add_error(
                    'batas_pendaftaran',
                    'Batas akhir pendaftaran tidak boleh melewati tanggal pelaksanaan event.',
                )
        return cleaned_data


class PendaftaranEventForm(StyledFormMixin, forms.Form):
    """Formulir konfirmasi pendaftaran peserta pada halaman detail event."""

    motivasi = forms.CharField(
        max_length=255,
        required=False,
        label='Catatan / Harapan Mengikuti Event (Opsional)',
        widget=forms.TextInput(
            attrs={'placeholder': 'Contoh: Ingin memperdalam keterampilan pengembangan web'}
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styling()


class PresensiPesertaForm(StyledFormMixin, forms.ModelForm):
    """Formulir pembaruan status kehadiran peserta oleh Organizer atau Admin."""

    class Meta:
        model = Pendaftaran
        fields = ('status',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styling()
