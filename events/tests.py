from datetime import date, datetime, time, timedelta
from io import StringIO
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from accounts.models import Profile
from .models import Event, Kategori, Pendaftaran

User = get_user_model()


class EventsCRUDAndRegistrationTests(TestCase):
    def setUp(self):
        call_command('seed_data', stdout=StringIO())

        self.admin = User.objects.create_superuser(
            username='admin_test',
            email='admin@test.local',
            password='AdminPassword#2027',
        )

        self.org1 = User.objects.create_user(
            username='org_satu',
            email='org1@test.local',
            password='OrgPassword#2027',
        )
        self.org1.profile.role = Profile.ROLE_ORGANIZER
        self.org1.profile.save()

        self.org2 = User.objects.create_user(
            username='org_dua',
            email='org2@test.local',
            password='OrgPassword#2027',
        )
        self.org2.profile.role = Profile.ROLE_ORGANIZER
        self.org2.profile.save()

        self.peserta1 = User.objects.create_user(
            username='peserta_satu',
            email='p1@test.local',
            password='PesertaPassword#2027',
        )
        self.peserta2 = User.objects.create_user(
            username='peserta_dua',
            email='p2@test.local',
            password='PesertaPassword#2027',
        )

    def test_seed_data_is_idempotent(self):
        initial_kat_count = Kategori.objects.count()
        initial_ev_count = Event.objects.count()
        call_command('seed_data', stdout=StringIO())
        self.assertEqual(Kategori.objects.count(), initial_kat_count)
        self.assertEqual(Event.objects.count(), initial_ev_count)
        self.assertEqual(initial_kat_count, 3)
        self.assertEqual(initial_ev_count, 3)

    def test_search_category_filter_and_pagination(self):
        # Uji search
        resp_search = self.client.get(reverse('events:list'), {'q': 'Web Development'})
        self.assertEqual(resp_search.status_code, 200)
        self.assertContains(resp_search, 'Workshop Web Development')
        self.assertNotContains(resp_search, 'Kompetisi Inovasi Mahasiswa')

        # Uji filter kategori
        resp_kat = self.client.get(reverse('events:list'), {'kategori': 'kompetisi'})
        self.assertEqual(resp_kat.status_code, 200)
        self.assertContains(resp_kat, 'Kompetisi Inovasi Mahasiswa')
        self.assertNotContains(resp_kat, 'Workshop Web Development')

        # Uji pagination (tambahkan 5 event disetujui sehingga total 8 > 6 per halaman)
        kat = Kategori.objects.get(slug='seminar')
        tz = timezone.get_current_timezone()
        for idx in range(5):
            Event.objects.create(
                judul=f'Seminar Pagination Uji {idx}',
                kategori=kat,
                penyelenggara=self.org1,
                nama_penyelenggara='Panitia Uji',
                deskripsi_singkat='Ringkasan pagination',
                deskripsi='Deskripsi lengkap pagination.',
                tanggal_event=date(2027, 8, 10 + idx),
                waktu_mulai=time(9, 0),
                waktu_selesai=time(11, 0),
                batas_pendaftaran=timezone.make_aware(datetime(2027, 8, 5, 23, 59), tz),
                lokasi='Ruang Seminar',
                kapasitas=50,
                status=Event.STATUS_APPROVED,
            )

        page1 = self.client.get(reverse('events:list'))
        self.assertEqual(len(page1.context['page_obj']), 6)
        page2 = self.client.get(reverse('events:list'), {'page': 2})
        self.assertEqual(len(page2.context['page_obj']), 2)

    def test_organizer_crud_pending_approval_and_ownership_protection(self):
        kat = Kategori.objects.get(slug='workshop')

        # Participant ditolak membuat event
        self.client.login(username='peserta_satu', password='PesertaPassword#2027')
        forbidden_create = self.client.get(reverse('events:create'))
        self.assertEqual(forbidden_create.status_code, 403)
        self.client.logout()

        # Organizer 1 membuat event baru -> status wajib pending
        self.client.login(username='org_satu', password='OrgPassword#2027')
        create_resp = self.client.post(
            reverse('events:create'),
            {
                'judul': 'Workshop Cloud Computing Kampus',
                'kategori': kat.pk,
                'nama_penyelenggara': 'UKM Cloud Kampus',
                'deskripsi_singkat': 'Belajar arsitektur cloud modern untuk mahasiswa.',
                'deskripsi': 'Deskripsi lengkap pelatihan cloud computing tingkat dasar hingga menengah.',
                'tanggal_event': '2027-09-20',
                'waktu_mulai': '09:00',
                'waktu_selesai': '12:00',
                'batas_pendaftaran': '2027-09-18T23:59',
                'lokasi': 'Lab Cloud Lt. 4',
                'kapasitas': 40,
            },
        )
        ev = Event.objects.get(judul='Workshop Cloud Computing Kampus')
        self.assertEqual(ev.status, Event.STATUS_PENDING)
        self.assertRedirects(create_resp, reverse('events:detail', kwargs={'slug': ev.slug}))

        # Belum muncul di daftar event publik karena masih pending
        public_list = self.client.get(reverse('events:list'))
        self.assertNotContains(public_list, 'Workshop Cloud Computing Kampus')
        self.client.logout()

        # Organizer 2 TIDAK BISA mengedit / menghapus / melihat peserta event milik Organizer 1
        self.client.login(username='org_dua', password='OrgPassword#2027')
        self.assertEqual(
            self.client.get(reverse('events:update', kwargs={'slug': ev.slug})).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(reverse('events:delete', kwargs={'slug': ev.slug})).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(reverse('events:participants', kwargs={'slug': ev.slug})).status_code,
            403,
        )
        self.client.logout()

        # Admin menyetujui event melalui dashboard admin
        self.client.login(username='admin_test', password='AdminPassword#2027')
        approve_resp = self.client.post(
            reverse('dashboard:admin_review_event', kwargs={'pk': ev.pk}),
            {'aksi': 'approve', 'catatan_admin': 'Data lengkap dan disetujui.'},
        )
        self.assertEqual(approve_resp.status_code, 302)
        ev.refresh_from_db()
        self.assertEqual(ev.status, Event.STATUS_APPROVED)
        self.client.logout()

        # Kini tampil di daftar event publik
        public_list_after = self.client.get(reverse('events:list'))
        self.assertContains(public_list_after, 'Workshop Cloud Computing Kampus')

        # Organizer 1 mengedit dan menghapus event miliknya
        self.client.login(username='org_satu', password='OrgPassword#2027')
        edit_resp = self.client.post(
            reverse('events:update', kwargs={'slug': ev.slug}),
            {
                'judul': 'Workshop Cloud Computing Kampus Edisi Revisi',
                'kategori': kat.pk,
                'nama_penyelenggara': 'UKM Cloud Kampus',
                'deskripsi_singkat': 'Belajar arsitektur cloud modern untuk mahasiswa.',
                'deskripsi': 'Deskripsi lengkap pelatihan cloud computing.',
                'tanggal_event': '2027-09-20',
                'waktu_mulai': '09:00',
                'waktu_selesai': '13:00',
                'batas_pendaftaran': '2027-09-18T23:59',
                'lokasi': 'Lab Cloud Lt. 4',
                'kapasitas': 45,
            },
        )
        ev.refresh_from_db()
        self.assertEqual(ev.kapasitas, 45)
        self.assertRedirects(edit_resp, reverse('events:detail', kwargs={'slug': ev.slug}))

        del_resp = self.client.post(reverse('events:delete', kwargs={'slug': ev.slug}))
        self.assertRedirects(del_resp, reverse('events:manage_list'))
        self.assertFalse(Event.objects.filter(pk=ev.pk).exists())

    def test_event_registration_rules_capacity_deadline_and_duplicate_prevention(self):
        kat = Kategori.objects.get(slug='seminar')
        future_deadline = timezone.now() + timedelta(days=10)
        future_date = (timezone.now() + timedelta(days=15)).date()

        ev = Event.objects.create(
            judul='Seminar Kuota Satu Kursi',
            kategori=kat,
            penyelenggara=self.org1,
            nama_penyelenggara='Himpunan',
            deskripsi_singkat='Uji kuota ketat',
            deskripsi='Deskripsi lengkap uji kuota ketat.',
            tanggal_event=future_date,
            waktu_mulai=time(9, 0),
            waktu_selesai=time(11, 0),
            batas_pendaftaran=future_deadline,
            lokasi='Ruang Uji',
            kapasitas=1,
            status=Event.STATUS_APPROVED,
        )

        # 1. Pengunjung belum login diarahkan ke halaman login
        anon_resp = self.client.post(reverse('events:register_event', kwargs={'slug': ev.slug}))
        self.assertEqual(anon_resp.status_code, 302)
        self.assertIn(reverse('accounts:login'), anon_resp.url)

        # 2. Peserta 1 berhasil mendaftar
        self.client.login(username='peserta_satu', password='PesertaPassword#2027')
        reg1_resp = self.client.post(
            reverse('events:register_event', kwargs={'slug': ev.slug}),
            {'motivasi': 'Ingin belajar mendalam'},
        )
        self.assertRedirects(reg1_resp, reverse('events:detail', kwargs={'slug': ev.slug}))
        self.assertEqual(Pendaftaran.objects.filter(event=ev).count(), 1)

        # 3. Pendaftaran ganda oleh Peserta 1 ditolak
        dup_resp = self.client.post(reverse('events:register_event', kwargs={'slug': ev.slug}))
        self.assertRedirects(dup_resp, reverse('events:detail', kwargs={'slug': ev.slug}))
        self.assertEqual(Pendaftaran.objects.filter(event=ev, peserta=self.peserta1).count(), 1)

        # Verifikasi UniqueConstraint level database secara langsung menggunakan savepoint atomic
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Pendaftaran.objects.create(event=ev, peserta=self.peserta1)

        # Verifikasi riwayat tampil pada dashboard peserta
        dash_resp = self.client.get(reverse('dashboard:participant'))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, 'Seminar Kuota Satu Kursi')
        self.client.logout()

        # 4. Peserta 2 gagal mendaftar karena kapasitas=1 sudah penuh
        self.client.login(username='peserta_dua', password='PesertaPassword#2027')
        full_resp = self.client.post(reverse('events:register_event', kwargs={'slug': ev.slug}))
        self.assertRedirects(full_resp, reverse('events:detail', kwargs={'slug': ev.slug}))
        self.assertFalse(Pendaftaran.objects.filter(event=ev, peserta=self.peserta2).exists())

        # 5. Event dengan batas pendaftaran sudah lewat ditolak
        ev_expired = Event.objects.create(
            judul='Seminar Batas Lewat',
            kategori=kat,
            penyelenggara=self.org1,
            nama_penyelenggara='Himpunan',
            deskripsi_singkat='Sudah tutup',
            deskripsi='Deskripsi lengkap sudah tutup.',
            tanggal_event=future_date,
            waktu_mulai=time(9, 0),
            waktu_selesai=time(11, 0),
            batas_pendaftaran=timezone.now() - timedelta(hours=2),
            lokasi='Ruang Uji',
            kapasitas=20,
            status=Event.STATUS_APPROVED,
        )
        self.client.post(reverse('events:register_event', kwargs={'slug': ev_expired.slug}))
        self.assertFalse(Pendaftaran.objects.filter(event=ev_expired).exists())
