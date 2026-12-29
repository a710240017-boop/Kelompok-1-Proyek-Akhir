from django.test import TestCase
from django.urls import reverse
from .models import PesanKontak


class ContactFormAndPersistenceTests(TestCase):
    def test_contact_page_saves_valid_message_to_database(self):
        url = reverse('contact:index')
        get_resp = self.client.get(url)
        self.assertEqual(get_resp.status_code, 200)

        post_resp = self.client.post(
            url,
            {
                'nama': 'Dewi Lestari',
                'email': 'dewi@kampus.ac.id',
                'subjek': 'Kerja Sama Publikasi Seminar',
                'pesan': 'Halo tim EventKita.id, kami ingin menanyakan prosedur publikasi seminar fakultas.',
            },
        )
        self.assertRedirects(post_resp, url)
        self.assertEqual(PesanKontak.objects.count(), 1)
        saved = PesanKontak.objects.first()
        self.assertEqual(saved.nama, 'Dewi Lestari')
        self.assertFalse(saved.sudah_dibaca)

    def test_contact_page_rejects_short_invalid_message(self):
        post_resp = self.client.post(
            reverse('contact:index'),
            {
                'nama': 'A',
                'email': 'bukan-email',
                'subjek': 'Tes',
                'pesan': 'Pendek',
            },
        )
        self.assertEqual(post_resp.status_code, 200)
        self.assertEqual(PesanKontak.objects.count(), 0)
