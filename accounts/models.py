from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Profil tambahan dan role untuk setiap pengguna Django Authentication."""

    ROLE_ADMIN = 'admin'
    ROLE_ORGANIZER = 'organizer'
    ROLE_PARTICIPANT = 'participant'

    ROLE_CHOICES = [
        (ROLE_ADMIN, 'Admin'),
        (ROLE_ORGANIZER, 'Organizer'),
        (ROLE_PARTICIPANT, 'Participant'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='Akun Pengguna',
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_PARTICIPANT,
        verbose_name='Peran Akun',
    )
    institusi = models.CharField(
        max_length=150,
        blank=True,
        verbose_name='Institusi / Fakultas / Organisasi',
    )
    nim_nip = models.CharField(
        max_length=40,
        blank=True,
        verbose_name='NIM / NIP / Identitas',
    )
    no_telepon = models.CharField(
        max_length=25,
        blank=True,
        verbose_name='Nomor Telepon',
    )
    bio = models.TextField(
        blank=True,
        verbose_name='Bio Singkat',
    )
    foto_profil = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
        verbose_name='Foto Profil',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Dibuat Pada')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Diperbarui Pada')

    class Meta:
        verbose_name = 'Profil Pengguna'
        verbose_name_plural = 'Profil Pengguna'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} ({self.get_role_display()})'

    @property
    def effective_role(self) -> str:
        if self.user.is_superuser or self.role == self.ROLE_ADMIN:
            return self.ROLE_ADMIN
        return self.role

    @property
    def is_admin(self) -> bool:
        return self.effective_role == self.ROLE_ADMIN

    @property
    def is_organizer(self) -> bool:
        return self.effective_role == self.ROLE_ORGANIZER

    @property
    def is_participant(self) -> bool:
        return self.effective_role == self.ROLE_PARTICIPANT


def ensure_user_profile(user) -> Profile:
    """Memastikan objek Profile selalu tersedia untuk instance User."""
    default_role = Profile.ROLE_ADMIN if user.is_superuser else Profile.ROLE_PARTICIPANT
    profile, _ = Profile.objects.get_or_create(
        user=user,
        defaults={'role': default_role},
    )
    if user.is_superuser and profile.role != Profile.ROLE_ADMIN:
        profile.role = Profile.ROLE_ADMIN
        profile.save(update_fields=['role', 'updated_at'])
    return profile


def get_user_role(user) -> str:
    """Mengembalikan role efektif pengguna ('admin', 'organizer', atau 'participant')."""
    if not user or not user.is_authenticated:
        return ''
    if user.is_superuser:
        return Profile.ROLE_ADMIN
    profile = ensure_user_profile(user)
    return profile.effective_role
