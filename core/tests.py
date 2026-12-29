from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from accounts.models import Profile
from contact.models import PesanKontak
from core.models import Notifikasi
from events.models import Event, Kategori, Pendaftaran
from gallery.models import Galeri

User = get_user_model()


class CoreAndAdminRegistryTests(TestCase):
    def setUp(self):
        call_command('seed_data')

    def test_home_page_renders_max_three_featured_events_and_placeholders(self):
        # Tambah event ke-4 untuk memastikan beranda tetap membatasi maksimal 3 event unggulan
        kat = Kategori.objects.get(slug='seminar')
        org = User.objects.first()
        from datetime import date, datetime, time
        from django.utils import timezone

        Event.objects.create(
            judul='Seminar Tambahan Keempat 2027',
            kategori=kat,
            penyelenggara=org,
            nama_penyelenggara='Himpunan Kampus',
            deskripsi_singkat='Ringkasan seminar keempat',
            deskripsi='Deskripsi lengkap seminar keempat.',
            tanggal_event=date(2027, 7, 10),
            waktu_mulai=time(9, 0),
            waktu_selesai=time(11, 0),
            batas_pendaftaran=timezone.make_aware(datetime(2027, 7, 8, 23, 59)),
            lokasi='Aula Kampus',
            kapasitas=100,
            status=Event.STATUS_APPROVED,
            is_featured=True,
        )

        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'EventKita')
        self.assertContains(response, 'Temukan Event, Perluas Pengalaman.')
        self.assertContains(response, 'images/logo.png')
        self.assertContains(response, 'images/hero-banner.jpg')
        self.assertLessEqual(len(response.context['featured_events']), 3)

    def test_about_page_renders_complete_sections(self):
        response = self.client.get(reverse('core:about'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Latar Belakang')
        self.assertContains(response, 'Visi EventKita.id')
        self.assertContains(response, 'Misi Pengembangan')
        self.assertContains(response, 'Profil Tim EventKita.id')

    def test_all_eight_models_registered_in_django_admin(self):
        registered_models = set(admin.site._registry.keys())
        expected_models = {
            User,
            Profile,
            Kategori,
            Event,
            Pendaftaran,
            Galeri,
            PesanKontak,
            Notifikasi,
        }
        self.assertTrue(expected_models.issubset(registered_models))
