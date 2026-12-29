from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm
from django.core.exceptions import ValidationError
from .models import Profile

User = get_user_model()


class StyledFormMixin:
    """Mixin untuk menerapkan class CSS seragam pada seluruh field form."""

    def _apply_styling(self):
        for name, field in self.fields.items():
            widget = field.widget
            existing = widget.attrs.get('class', '')
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = f'{existing} form-check-input'.strip()
            elif isinstance(widget, forms.Select):
                widget.attrs['class'] = f'{existing} form-select'.strip()
            else:
                widget.attrs['class'] = f'{existing} form-control'.strip()


class RegisterForm(StyledFormMixin, UserCreationForm):
    """
    Formulir registrasi pengguna publik.
    Secara ketat menolak pembuatan akun Admin melalui registrasi website.
    """

    PUBLIC_ROLE_CHOICES = [
        (Profile.ROLE_PARTICIPANT, 'Participant — Peserta Kegiatan / Mahasiswa'),
        (Profile.ROLE_ORGANIZER, 'Organizer — Penyelenggara Event / UKM / Himpunan'),
    ]

    first_name = forms.CharField(
        max_length=100,
        required=True,
        label='Nama Depan',
        widget=forms.TextInput(attrs={'placeholder': 'Contoh: Budi'}),
    )
    last_name = forms.CharField(
        max_length=100,
        required=False,
        label='Nama Belakang',
        widget=forms.TextInput(attrs={'placeholder': 'Contoh: Santoso'}),
    )
    email = forms.EmailField(
        required=True,
        label='Email Kampus / Pribadi',
        widget=forms.EmailInput(attrs={'placeholder': 'nama@kampus.ac.id'}),
    )
    role = forms.ChoiceField(
        choices=PUBLIC_ROLE_CHOICES,
        required=False,
        initial=Profile.ROLE_PARTICIPANT,
        label='Jenis Akun',
        help_text='Akun Organizer membutuhkan persetujuan Admin setiap kali menerbitkan event baru.',
    )
    institusi = forms.CharField(
        max_length=150,
        required=False,
        label='Fakultas / Program Studi / Organisasi',
        widget=forms.TextInput(attrs={'placeholder': 'Contoh: Fakultas Ilmu Komputer'}),
    )
    no_telepon = forms.CharField(
        max_length=25,
        required=False,
        label='Nomor Telepon / WhatsApp',
        widget=forms.TextInput(attrs={'placeholder': 'Contoh: 081234567890'}),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'role',
            'institusi',
            'no_telepon',
            'password1',
            'password2',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Username'
        self.fields['username'].widget.attrs['placeholder'] = 'Contoh: budisantoso'
        self.fields['password1'].label = 'Kata Sandi'
        self.fields['password1'].widget.attrs['placeholder'] = 'Minimal 8 karakter kombinasi huruf & angka'
        self.fields['password2'].label = 'Konfirmasi Kata Sandi'
        self.fields['password2'].widget.attrs['placeholder'] = 'Ketik ulang kata sandi'
        self._apply_styling()

        # Validasi eksplisit pada raw data jika seseorang mencoba mengirim role=admin
        if self.is_bound:
            raw_role = (self.data.get('role') or '').strip().lower()
            if raw_role == Profile.ROLE_ADMIN:
                self.add_error(
                    'role',
                    'Pembuatan akun Admin melalui formulir registrasi tidak diizinkan.',
                )

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('Alamat email ini sudah terdaftar pada akun lain.')
        return email

    def clean_role(self):
        role = (self.cleaned_data.get('role') or '').strip().lower()
        if not role:
            return Profile.ROLE_PARTICIPANT
        if role == Profile.ROLE_ADMIN:
            raise ValidationError('Pembuatan akun Admin melalui formulir registrasi tidak diizinkan.')
        if role not in (Profile.ROLE_PARTICIPANT, Profile.ROLE_ORGANIZER):
            raise ValidationError('Pilihan jenis akun tidak valid.')
        return role

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name'].strip()
        user.last_name = (self.cleaned_data.get('last_name') or '').strip()
        # Pastikan tidak pernah menjadi staff/superuser dari form registrasi publik
        user.is_staff = False
        user.is_superuser = False
        selected_role = self.cleaned_data.get('role') or Profile.ROLE_PARTICIPANT
        if selected_role == Profile.ROLE_ADMIN:
            selected_role = Profile.ROLE_PARTICIPANT

        if commit:
            user.save()
            profile = user.profile
            profile.role = selected_role
            profile.institusi = (self.cleaned_data.get('institusi') or '').strip()
            profile.no_telepon = (self.cleaned_data.get('no_telepon') or '').strip()
            profile.save()
        return user


class LoginForm(StyledFormMixin, AuthenticationForm):
    """Formulir login dengan label Bahasa Indonesia."""

    username = forms.CharField(
        label='Username',
        widget=forms.TextInput(attrs={'placeholder': 'Masukkan username Anda', 'autofocus': True}),
    )
    password = forms.CharField(
        label='Kata Sandi',
        strip=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Masukkan kata sandi'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styling()


class UserUpdateForm(StyledFormMixin, forms.ModelForm):
    """Formulir pembaruan identitas dasar pengguna."""

    email = forms.EmailField(required=True, label='Alamat Email')

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        labels = {
            'first_name': 'Nama Depan',
            'last_name': 'Nama Belakang',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styling()

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        qs = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError('Email ini sudah digunakan oleh pengguna lain.')
        return email


class ProfileUpdateForm(StyledFormMixin, forms.ModelForm):
    """Formulir pembaruan profil tambahan pengguna."""

    class Meta:
        model = Profile
        fields = ('institusi', 'nim_nip', 'no_telepon', 'bio', 'foto_profil')
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tuliskan profil singkat Anda...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styling()

    def clean_foto_profil(self):
        foto = self.cleaned_data.get('foto_profil')
        if foto and hasattr(foto, 'size') and foto.size > 2 * 1024 * 1024:
            raise ValidationError('Ukuran foto profil maksimal 2 MB.')
        return foto


class StyledPasswordChangeForm(StyledFormMixin, PasswordChangeForm):
    """Formulir ubah password dengan tampilan seragam."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].label = 'Kata Sandi Saat Ini'
        self.fields['new_password1'].label = 'Kata Sandi Baru'
        self.fields['new_password2'].label = 'Konfirmasi Kata Sandi Baru'
        self._apply_styling()


class AdminUserRoleForm(StyledFormMixin, forms.Form):
    """Formulir pengelolaan pengguna oleh Admin melalui Dashboard Admin."""

    ROLE_MANAGE_CHOICES = [
        (Profile.ROLE_PARTICIPANT, 'Participant'),
        (Profile.ROLE_ORGANIZER, 'Organizer'),
        (Profile.ROLE_ADMIN, 'Admin'),
    ]

    role = forms.ChoiceField(choices=ROLE_MANAGE_CHOICES, label='Peran Pengguna')
    is_active = forms.BooleanField(required=False, label='Akun Aktif')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styling()
