from io import StringIO
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse
from .models import Profile, get_user_role

User = get_user_model()


class AccountsAndSetupDemoTests(TestCase):
    def test_participant_registration_and_login_flow(self):
        reg_url = reverse('accounts:register')
        response = self.client.post(
            reg_url,
            {
                'username': 'mahasiswa01',
                'first_name': 'Rina',
                'last_name': 'Putri',
                'email': 'rina@kampus.ac.id',
                'role': 'participant',
                'institusi': 'Fakultas Ilmu Komputer',
                'no_telepon': '08123456789',
                'password1': 'SandiKuat#2027',
                'password2': 'SandiKuat#2027',
            },
        )
        self.assertRedirects(response, reverse('dashboard:index'), fetch_redirect_response=False)
        user = User.objects.get(username='mahasiswa01')
        self.assertEqual(get_user_role(user), Profile.ROLE_PARTICIPANT)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

        # Logout via POST lalu login kembali
        logout_resp = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(logout_resp, reverse('core:home'))

        login_resp = self.client.post(
            reverse('accounts:login'),
            {'username': 'mahasiswa01', 'password': 'SandiKuat#2027'},
        )
        self.assertRedirects(login_resp, reverse('dashboard:index'), fetch_redirect_response=False)

    def test_registration_blocks_admin_role_creation(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'hackeradmin',
                'first_name': 'Fake',
                'last_name': 'Admin',
                'email': 'fakeadmin@kampus.ac.id',
                'role': 'admin',
                'password1': 'SandiKuat#2027',
                'password2': 'SandiKuat#2027',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='hackeradmin').exists())

    def test_profile_update_by_logged_in_user(self):
        user = User.objects.create_user(
            username='peserta_uji',
            email='awal@kampus.ac.id',
            password='SandiAwal#2027',
        )
        self.client.login(username='peserta_uji', password='SandiAwal#2027')
        resp = self.client.post(
            reverse('accounts:profile'),
            {
                'first_name': 'Andi',
                'last_name': 'Wijaya',
                'email': 'andi.wijaya@kampus.ac.id',
                'institusi': 'Teknik Sistem Informasi',
                'nim_nip': '2310511099',
                'no_telepon': '081122334455',
                'bio': 'Antusias mengikuti workshop teknologi.',
            },
        )
        self.assertRedirects(resp, reverse('accounts:profile'))
        user.refresh_from_db()
        self.assertEqual(user.first_name, 'Andi')
        self.assertEqual(user.profile.institusi, 'Teknik Sistem Informasi')

    @override_settings(DEBUG=True)
    def test_setup_demo_creates_hashed_accounts_and_never_overwrites_existing_password(self):
        out = StringIO()
        call_command('setup_demo', stdout=out)

        admin_u = User.objects.get(username='admin')
        org_u = User.objects.get(username='organizer')
        peserta_u = User.objects.get(username='peserta')

        self.assertTrue(admin_u.check_password('EventKitaLocal#2027'))
        self.assertNotEqual(admin_u.password, 'EventKitaLocal#2027')
        self.assertEqual(get_user_role(admin_u), Profile.ROLE_ADMIN)
        self.assertEqual(get_user_role(org_u), Profile.ROLE_ORGANIZER)
        self.assertEqual(get_user_role(peserta_u), Profile.ROLE_PARTICIPANT)

        # Ubah password peserta lalu jalankan setup_demo lagi -> password baru TIDAK boleh tertimpa
        peserta_u.set_password('PasswordBaruSaya#99')
        peserta_u.save()

        call_command('setup_demo', stdout=StringIO())
        peserta_u.refresh_from_db()
        self.assertTrue(peserta_u.check_password('PasswordBaruSaya#99'))
        self.assertFalse(peserta_u.check_password('PesertaEvent#2027'))

    @override_settings(DEBUG=False)
    def test_setup_demo_refused_in_production_debug_false(self):
        with self.assertRaises(CommandError):
            call_command('setup_demo', stdout=StringIO())
        self.assertFalse(User.objects.filter(username='admin').exists())
