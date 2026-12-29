from django.contrib import messages
from django.shortcuts import redirect, render
from core.models import Notifikasi
from .forms import PesanKontakForm


def contact_view(request):
    """Halaman Kontak publik untuk melihat informasi sekretariat dan mengirim pesan."""
    if request.method == 'POST':
        form = PesanKontakForm(request.POST)
        if form.is_valid():
            pesan = form.save(commit=False)
            if request.user.is_authenticated:
                pesan.pengirim = request.user
            pesan.save()

            Notifikasi.kirim_ke_admin(
                judul=f'Pesan Kontak Baru: {pesan.subjek}',
                pesan=f'Pesan baru dari {pesan.nama} ({pesan.email}).',
                tipe=Notifikasi.TIPE_INFO,
                tautan='/dashboard/admin/pesan/',
            )

            messages.success(
                request,
                'Terima kasih! Pesan Anda telah kami terima dan tersimpan di sistem.',
            )
            return redirect('contact:index')
        messages.error(request, 'Gagal mengirim pesan. Mohon periksa kembali formulir kontak.')
    else:
        initial = {}
        if request.user.is_authenticated:
            initial['nama'] = request.user.get_full_name() or request.user.username
            initial['email'] = request.user.email
        form = PesanKontakForm(initial=initial)

    info_kontak = {
        'alamat': 'Gedung Pusat Kegiatan Mahasiswa Lt. 2, Kampus Terpadu',
        'email': 'sekretariat@eventkita.id',
        'telepon': '(021) 555-0194',
        'jam_layanan': 'Senin – Jumat, 08.00 – 16.00 WIB',
    }
    return render(request, 'contact/contact.html', {'form': form, 'info_kontak': info_kontak})
