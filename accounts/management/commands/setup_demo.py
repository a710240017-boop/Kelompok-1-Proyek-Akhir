from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from accounts.models import Profile, ensure_user_profile
from events.models import Event
from gallery.models import Galeri

User = get_user_model()


class Command(BaseCommand):
    help = (
        'Membuat akun demonstrasi lokal (admin, organizer, peserta) HANYA saat DEBUG=True '
        'tanpa menimpa password akun yang sudah ada.'
    )

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError(
                'DITOLAK: Management command setup_demo hanya boleh dijalankan pada lingkungan '
                'lokal dengan DEBUG=True. Jangan mengaktifkan akun demo pada production.'
            )

        demo_accounts = [
            {
                'username': 'admin',
                'password': 'EventKitaLocal#2027',
                'email': 'admin.demo@eventkita.local',
                'first_name': 'Administrator',
                'last_name': 'EventKita',
                'role': Profile.ROLE_ADMIN,
                'institusi': 'Pengelola Sistem EventKita.id',
                'is_staff': True,
                'is_superuser': True,
            },
            {
                'username': 'organizer',
                'password': 'OrganizerEvent#2027',
                'email': 'organizer.demo@eventkita.local',
                'first_name': 'Panitia',
                'last_name': 'Kampus',
                'role': Profile.ROLE_ORGANIZER,
                'institusi': 'BEM & Himpunan Mahasiswa Kampus',
                'is_staff': False,
                'is_superuser': False,
            },
            {
                'username': 'peserta',
                'password': 'PesertaEvent#2027',
                'email': 'peserta.demo@eventkita.local',
                'first_name': 'Mahasiswa',
                'last_name': 'Peserta',
                'role': Profile.ROLE_PARTICIPANT,
                'institusi': 'Fakultas Ilmu Komputer',
                'is_staff': False,
                'is_superuser': False,
            },
        ]

        organizer_user = None

        for spec in demo_accounts:
            username = spec['username']
            existing_user = User.objects.filter(username=username).first()

            if existing_user is not None:
                # JANGAN pernah menimpa password akun yang sudah ada
                ensure_user_profile(existing_user)
                self.stdout.write(
                    self.style.WARNING(
                        f'  - Akun "{username}" sudah ada. Password lama dipertahankan (tidak ditimpa).'
                    )
                )
                if username == 'organizer':
                    organizer_user = existing_user
                continue

            user = User(
                username=username,
                email=spec['email'],
                first_name=spec['first_name'],
                last_name=spec['last_name'],
                is_staff=spec['is_staff'],
                is_superuser=spec['is_superuser'],
                is_active=True,
            )
            # Gunakan password hashing bawaan Django melalui set_password
            user.set_password(spec['password'])
            user.save()

            profile = ensure_user_profile(user)
            profile.role = spec['role']
            profile.institusi = spec['institusi']
            profile.save(update_fields=['role', 'institusi', 'updated_at'])

            if username == 'organizer':
                organizer_user = user

            self.stdout.write(
                self.style.SUCCESS(f'  - Akun demo "{username}" ({spec["role"]}) berhasil dibuat.')
            )

        # Jika seed_data dijalankan sebelum setup_demo, kaitkan data contoh ke organizer demo lokal
        if organizer_user is not None:
            Event.objects.filter(
                is_demo=True,
                penyelenggara__username='sistem_penyelenggara',
            ).update(penyelenggara=organizer_user)
            Galeri.objects.filter(
                is_demo=True,
                diunggah_oleh__username='sistem_penyelenggara',
            ).update(diunggah_oleh=organizer_user)

        self.stdout.write(
            self.style.SUCCESS(
                'Inisialisasi akun demonstrasi lokal selesai (khusus pengembangan lokal DEBUG=True).'
            )
        )
