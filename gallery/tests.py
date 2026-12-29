import shutil
import tempfile
from io import BytesIO
from PIL import Image
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from accounts.models import Profile
from .models import Galeri

User = get_user_model()

TEMP_MEDIA_ROOT = tempfile.mkdtemp()


def _make_test_image(filename='uji.png'):
    buf = BytesIO()
    img = Image.new('RGB', (120, 80), color=(37, 99, 235))
    img.save(buf, format='PNG')
    buf.seek(0)
    return SimpleUploadedFile(filename, buf.read(), content_type='image/png')


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class GalleryCRUDTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.org1 = User.objects.create_user(username='gal_org1', password='Password#2027')
        self.org1.profile.role = Profile.ROLE_ORGANIZER
        self.org1.profile.save()

        self.org2 = User.objects.create_user(username='gal_org2', password='Password#2027')
        self.org2.profile.role = Profile.ROLE_ORGANIZER
        self.org2.profile.save()

        self.peserta = User.objects.create_user(username='gal_peserta', password='Password#2027')

    def test_gallery_placeholder_upload_edit_delete_and_permissions(self):
        # Participant tidak dapat menambah galeri
        self.client.login(username='gal_peserta', password='Password#2027')
        self.assertEqual(self.client.get(reverse('gallery:create')).status_code, 403)
        self.client.logout()

        # Organizer 1 menambah item galeri dengan upload foto
        self.client.login(username='gal_org1', password='Password#2027')
        create_resp = self.client.post(
            reverse('gallery:create'),
            {
                'judul': 'Dokumentasi Uji Upload',
                'keterangan': 'Keterangan lengkap dokumentasi foto kegiatan kampus.',
                'foto': _make_test_image(),
            },
        )
        self.assertRedirects(create_resp, reverse('gallery:list'))
        item = Galeri.objects.get(judul='Dokumentasi Uji Upload')
        self.assertTrue(bool(item.foto))

        # Organizer 1 juga dapat menambah item tanpa foto -> tampil placeholder
        self.client.post(
            reverse('gallery:create'),
            {
                'judul': 'Dokumentasi Tanpa Foto',
                'keterangan': 'Item ini menggunakan placeholder karena belum ada file foto.',
            },
        )
        list_resp = self.client.get(reverse('gallery:list'))
        self.assertContains(list_resp, 'Placeholder Foto Galeri')
        self.client.logout()

        # Organizer 2 ditolak mengedit / menghapus galeri milik Organizer 1
        self.client.login(username='gal_org2', password='Password#2027')
        self.assertEqual(
            self.client.post(reverse('gallery:update', kwargs={'pk': item.pk})).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(reverse('gallery:delete', kwargs={'pk': item.pk})).status_code,
            403,
        )
        self.client.logout()

        # Organizer 1 mengedit dan menghapus galerinya sendiri
        self.client.login(username='gal_org1', password='Password#2027')
        edit_resp = self.client.post(
            reverse('gallery:update', kwargs={'pk': item.pk}),
            {
                'judul': 'Dokumentasi Uji Upload Diperbarui',
                'keterangan': 'Keterangan dokumentasi setelah diperbarui oleh pemilik.',
            },
        )
        self.assertRedirects(edit_resp, reverse('gallery:list'))
        item.refresh_from_db()
        self.assertEqual(item.judul, 'Dokumentasi Uji Upload Diperbarui')

        del_resp = self.client.post(reverse('gallery:delete', kwargs={'pk': item.pk}))
        self.assertRedirects(del_resp, reverse('gallery:list'))
        self.assertFalse(Galeri.objects.filter(pk=item.pk).exists())
