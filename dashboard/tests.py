from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from accounts.models import Profile
from events.models import Kategori

User = get_user_model()


class DashboardRoleAccessTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='dash_admin',
            email='admin@dash.local',
            password='Password#2027',
        )
        self.organizer = User.objects.create_user(
            username='dash_org',
            email='org@dash.local',
            password='Password#2027',
        )
        self.organizer.profile.role = Profile.ROLE_ORGANIZER
        self.organizer.profile.save()

        self.participant = User.objects.create_user(
            username='dash_peserta',
            email='peserta@dash.local',
            password='Password#2027',
        )

    def test_separate_dashboards_enforce_strict_role_permissions(self):
        # Participant hanya bisa mengakses /dashboard/participant/
        self.client.login(username='dash_peserta', password='Password#2027')
        self.assertRedirects(self.client.get(reverse('dashboard:index')), reverse('dashboard:participant'))
        self.assertEqual(self.client.get(reverse('dashboard:participant')).status_code, 200)
        self.assertEqual(self.client.get(reverse('dashboard:organizer')).status_code, 403)
        self.assertEqual(self.client.get(reverse('dashboard:admin')).status_code, 403)
        self.client.logout()

        # Organizer hanya bisa mengakses /dashboard/organizer/
        self.client.login(username='dash_org', password='Password#2027')
        self.assertRedirects(self.client.get(reverse('dashboard:index')), reverse('dashboard:organizer'))
        self.assertEqual(self.client.get(reverse('dashboard:organizer')).status_code, 200)
        self.assertEqual(self.client.get(reverse('dashboard:participant')).status_code, 403)
        self.assertEqual(self.client.get(reverse('dashboard:admin')).status_code, 403)
        self.client.logout()

        # Admin mengakses /dashboard/admin/ beserta sub-fitur pengelolaan
        self.client.login(username='dash_admin', password='Password#2027')
        self.assertRedirects(self.client.get(reverse('dashboard:index')), reverse('dashboard:admin'))
        self.assertEqual(self.client.get(reverse('dashboard:admin')).status_code, 200)
        self.assertEqual(self.client.get(reverse('dashboard:admin_users')).status_code, 200)
        self.assertEqual(self.client.get(reverse('dashboard:admin_categories')).status_code, 200)
        self.assertEqual(self.client.get(reverse('dashboard:admin_registrations')).status_code, 200)
        self.assertEqual(self.client.get(reverse('dashboard:admin_messages')).status_code, 200)

        # Admin menambah kategori baru dari dashboard
        cat_resp = self.client.post(
            reverse('dashboard:admin_categories'),
            {'nama': 'Kuliah Tamu', 'deskripsi': 'Sesi kuliah tamu praktisi industri.', 'urutan': 4},
        )
        self.assertRedirects(cat_resp, reverse('dashboard:admin_categories'))
        self.assertTrue(Kategori.objects.filter(nama='Kuliah Tamu').exists())
