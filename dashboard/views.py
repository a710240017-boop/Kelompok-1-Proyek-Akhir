from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from accounts.decorators import admin_required, organizer_required, participant_required
from accounts.forms import AdminUserRoleForm
from accounts.models import Profile, ensure_user_profile, get_user_role
from contact.models import PesanKontak
from core.models import Notifikasi
from events.forms import KategoriForm
from events.models import Event, Kategori, Pendaftaran
from gallery.models import Galeri

User = get_user_model()


@login_required
def dashboard_redirect_view(request):
    """Mengarahkan pengguna secara otomatis ke URL dashboard sesuai jenis akunnya."""
    role = get_user_role(request.user)
    if role == Profile.ROLE_ADMIN:
        return redirect('dashboard:admin')
    if role == Profile.ROLE_ORGANIZER:
        return redirect('dashboard:organizer')
    return redirect('dashboard:participant')


# ============================================================================
# DASHBOARD ADMIN (/dashboard/admin/ dan sub-menu pengelolaan penuh)
# ============================================================================


@admin_required
def admin_dashboard_view(request):
    """Dashboard utama Admin dengan ringkasan seluruh sistem dan antrean persetujuan event."""
    metrics = {
        'total_users': User.objects.count(),
        'total_organizers': Profile.objects.filter(role=Profile.ROLE_ORGANIZER).count(),
        'total_participants': Profile.objects.filter(role=Profile.ROLE_PARTICIPANT).count(),
        'total_events': Event.objects.count(),
        'pending_events': Event.objects.filter(status=Event.STATUS_PENDING).count(),
        'approved_events': Event.objects.filter(status=Event.STATUS_APPROVED).count(),
        'rejected_events': Event.objects.filter(status=Event.STATUS_REJECTED).count(),
        'total_kategori': Kategori.objects.count(),
        'total_pendaftaran': Pendaftaran.objects.count(),
        'total_galeri': Galeri.objects.count(),
        'unread_pesan': PesanKontak.objects.filter(sudah_dibaca=False).count(),
        'total_pesan': PesanKontak.objects.count(),
    }

    pending_events_list = (
        Event.objects.filter(status=Event.STATUS_PENDING)
        .select_related('kategori', 'penyelenggara')
        .order_by('created_at')
    )
    recent_events = (
        Event.objects.select_related('kategori', 'penyelenggara')
        .order_by('-created_at')[:6]
    )
    recent_registrations = (
        Pendaftaran.objects.select_related('event', 'peserta')
        .order_by('-tanggal_daftar')[:6]
    )
    recent_messages = PesanKontak.objects.order_by('sudah_dibaca', '-created_at')[:5]

    context = {
        'metrics': metrics,
        'pending_events_list': pending_events_list,
        'recent_events': recent_events,
        'recent_registrations': recent_registrations,
        'recent_messages': recent_messages,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@admin_required
@require_POST
def admin_review_event_view(request, pk):
    """Menyetujui, menolak, atau mengatur status unggulan sebuah Event oleh Admin."""
    event = get_object_or_404(Event, pk=pk)
    aksi = (request.POST.get('aksi') or '').strip()
    catatan = (request.POST.get('catatan_admin') or '').strip()

    if aksi == 'approve':
        event.status = Event.STATUS_APPROVED
        if catatan:
            event.catatan_admin = catatan
        event.save(update_fields=['status', 'catatan_admin', 'updated_at'])
        Notifikasi.kirim(
            user=event.penyelenggara,
            judul=f'Event Disetujui: {event.judul}',
            pesan='Selamat! Event Anda telah disetujui Admin dan kini tampil di daftar publik.',
            tipe=Notifikasi.TIPE_SUCCESS,
            tautan=event.get_absolute_url(),
        )
        messages.success(request, f'Event "{event.judul}" berhasil disetujui.')

    elif aksi == 'reject':
        event.status = Event.STATUS_REJECTED
        event.catatan_admin = catatan or 'Belum memenuhi kelengkapan informasi publikasi.'
        event.save(update_fields=['status', 'catatan_admin', 'updated_at'])
        Notifikasi.kirim(
            user=event.penyelenggara,
            judul=f'Event Perlu Revisi / Ditolak: {event.judul}',
            pesan=f'Catatan Admin: {event.catatan_admin}',
            tipe=Notifikasi.TIPE_WARNING,
            tautan='/dashboard/organizer/',
        )
        messages.warning(request, f'Event "{event.judul}" telah ditolak dengan catatan peninjauan.')

    elif aksi == 'toggle_featured':
        event.is_featured = not event.is_featured
        event.save(update_fields=['is_featured', 'updated_at'])
        label = 'ditambahkan ke' if event.is_featured else 'dihapus dari'
        messages.info(request, f'Event "{event.judul}" {label} daftar unggulan Beranda.')

    next_url = request.POST.get('next') or ''
    if next_url.startswith('/'):
        return redirect(next_url)
    return redirect('dashboard:admin')


@admin_required
def admin_users_view(request):
    """Halaman pengelolaan pengguna oleh Admin."""
    users_qs = User.objects.select_related('profile').order_by('-date_joined')
    search_query = (request.GET.get('q') or '').strip()
    role_filter = (request.GET.get('role') or '').strip()

    if search_query:
        users_qs = users_qs.filter(
            Q(username__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
        )
    if role_filter in (Profile.ROLE_ADMIN, Profile.ROLE_ORGANIZER, Profile.ROLE_PARTICIPANT):
        users_qs = users_qs.filter(profile__role=role_filter)

    paginator = Paginator(users_qs, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'dashboard/admin_users.html',
        {
            'page_obj': page_obj,
            'search_query': search_query,
            'role_filter': role_filter,
        },
    )


@admin_required
@require_POST
def admin_user_update_view(request, pk):
    """Mengubah role atau status aktif akun pengguna melalui Dashboard Admin."""
    target_user = get_object_or_404(User, pk=pk)
    profile = ensure_user_profile(target_user)

    if target_user.pk == request.user.pk:
        messages.warning(request, 'Demi keamanan, Anda tidak dapat mengubah role/status akun Anda sendiri.')
        return redirect('dashboard:admin_users')

    form = AdminUserRoleForm(request.POST)
    if form.is_valid():
        new_role = form.cleaned_data['role']
        is_active = form.cleaned_data['is_active']

        target_user.is_active = is_active
        if new_role == Profile.ROLE_ADMIN:
            target_user.is_staff = True
        elif not target_user.is_superuser:
            target_user.is_staff = False
        target_user.save(update_fields=['is_active', 'is_staff'])

        if target_user.is_superuser and new_role != Profile.ROLE_ADMIN:
            messages.warning(
                request,
                'Akun Superuser tetap mempertahankan role Admin. Status aktif telah diperbarui.',
            )
        else:
            profile.role = new_role
            profile.save(update_fields=['role', 'updated_at'])
            messages.success(
                request,
                f'Pengguna "{target_user.username}" diperbarui (Role: {profile.get_role_display()}, Aktif: {is_active}).',
            )
    else:
        messages.error(request, 'Input pengelolaan pengguna tidak valid.')

    return redirect('dashboard:admin_users')


@admin_required
def admin_categories_view(request):
    """Halaman pengelolaan Kategori Event oleh Admin (Tambah & Daftar)."""
    if request.method == 'POST':
        form = KategoriForm(request.POST)
        if form.is_valid():
            kat = form.save()
            messages.success(request, f'Kategori "{kat.nama}" berhasil ditambahkan.')
            return redirect('dashboard:admin_categories')
        messages.error(request, 'Gagal menambahkan kategori. Periksa kembali isian Anda.')
    else:
        form = KategoriForm()

    kategori_list = Kategori.objects.annotate(total_event=Count('events')).order_by('urutan', 'nama')
    return render(
        request,
        'dashboard/admin_categories.html',
        {'kategori_list': kategori_list, 'form': form},
    )


@admin_required
def admin_category_edit_view(request, pk):
    """Edit Kategori Event oleh Admin."""
    kategori = get_object_or_404(Kategori, pk=pk)
    if request.method == 'POST':
        form = KategoriForm(request.POST, instance=kategori)
        if form.is_valid():
            form.save()
            messages.success(request, f'Kategori "{kategori.nama}" berhasil diperbarui.')
            return redirect('dashboard:admin_categories')
        messages.error(request, 'Gagal memperbarui kategori.')
    else:
        form = KategoriForm(instance=kategori)

    return render(
        request,
        'dashboard/admin_category_edit.html',
        {'form': form, 'kategori': kategori},
    )


@admin_required
@require_POST
def admin_category_delete_view(request, pk):
    """Hapus Kategori Event jika tidak sedang digunakan oleh Event."""
    kategori = get_object_or_404(Kategori, pk=pk)
    try:
        nama = kategori.nama
        kategori.delete()
        messages.success(request, f'Kategori "{nama}" berhasil dihapus.')
    except ProtectedError:
        messages.error(
            request,
            f'Kategori "{kategori.nama}" tidak dapat dihapus karena masih digunakan oleh event terdaftar.',
        )
    return redirect('dashboard:admin_categories')


@admin_required
def admin_registrations_view(request):
    """Halaman pengelolaan seluruh pendaftaran peserta oleh Admin."""
    qs = Pendaftaran.objects.select_related('event', 'peserta', 'event__kategori').order_by('-tanggal_daftar')
    search_query = (request.GET.get('q') or '').strip()
    if search_query:
        qs = qs.filter(
            Q(kode_tiket__icontains=search_query)
            | Q(event__judul__icontains=search_query)
            | Q(peserta__username__icontains=search_query)
        )

    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(
        request,
        'dashboard/admin_registrations.html',
        {'page_obj': page_obj, 'search_query': search_query},
    )


@admin_required
@require_POST
def admin_registration_delete_view(request, pk):
    """Menghapus data pendaftaran peserta oleh Admin."""
    reg = get_object_or_404(Pendaftaran, pk=pk)
    kode = reg.kode_tiket
    reg.delete()
    messages.success(request, f'Data pendaftaran {kode} berhasil dihapus.')
    return redirect('dashboard:admin_registrations')


@admin_required
def admin_messages_view(request):
    """Halaman pengelolaan pesan kontak pengunjung oleh Admin."""
    qs = PesanKontak.objects.select_related('pengirim').order_by('sudah_dibaca', '-created_at')
    filter_status = (request.GET.get('status') or '').strip()
    if filter_status == 'unread':
        qs = qs.filter(sudah_dibaca=False)

    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(
        request,
        'dashboard/admin_messages.html',
        {'page_obj': page_obj, 'filter_status': filter_status},
    )


@admin_required
@require_POST
def admin_message_toggle_read_view(request, pk):
    """Menandai pesan kontak sebagai sudah dibaca / belum dibaca."""
    pesan = get_object_or_404(PesanKontak, pk=pk)
    pesan.sudah_dibaca = not pesan.sudah_dibaca
    pesan.save(update_fields=['sudah_dibaca'])
    label = 'sudah dibaca' if pesan.sudah_dibaca else 'belum dibaca'
    messages.info(request, f'Pesan "{pesan.subjek}" ditandai {label}.')
    return redirect('dashboard:admin_messages')


@admin_required
@require_POST
def admin_message_delete_view(request, pk):
    """Menghapus pesan kontak pengunjung."""
    pesan = get_object_or_404(PesanKontak, pk=pk)
    subjek = pesan.subjek
    pesan.delete()
    messages.success(request, f'Pesan "{subjek}" berhasil dihapus.')
    return redirect('dashboard:admin_messages')


# ============================================================================
# DASHBOARD ORGANIZER (/dashboard/organizer/)
# ============================================================================


@organizer_required
def organizer_dashboard_view(request):
    """Dashboard Organizer yang hanya menampilkan dan mengelola data milik organizer terkait."""
    my_events = (
        Event.objects.filter(penyelenggara=request.user)
        .select_related('kategori')
        .order_by('-created_at')
    )

    my_registrations = (
        Pendaftaran.objects.filter(event__penyelenggara=request.user)
        .select_related('event', 'peserta')
        .order_by('-tanggal_daftar')
    )

    my_gallery = (
        Galeri.objects.filter(diunggah_oleh=request.user)
        .select_related('event')
        .order_by('-created_at')
    )

    metrics = {
        'total_events': my_events.count(),
        'approved_events': my_events.filter(status=Event.STATUS_APPROVED).count(),
        'pending_events': my_events.filter(status=Event.STATUS_PENDING).count(),
        'rejected_events': my_events.filter(status=Event.STATUS_REJECTED).count(),
        'total_peserta': my_registrations.filter(
            status__in=[Pendaftaran.STATUS_TERDAFTAR, Pendaftaran.STATUS_HADIR]
        ).count(),
        'total_galeri': my_gallery.count(),
    }

    recent_notifications = Notifikasi.objects.filter(user=request.user).order_by('-created_at')[:5]

    context = {
        'metrics': metrics,
        'my_events': my_events[:8],
        'recent_participants': my_registrations[:8],
        'my_gallery': my_gallery[:4],
        'recent_notifications': recent_notifications,
    }
    return render(request, 'dashboard/organizer_dashboard.html', context)


# ============================================================================
# DASHBOARD PARTICIPANT (/dashboard/participant/)
# ============================================================================


@participant_required
def participant_dashboard_view(request):
    """Dashboard Participant untuk memantau riwayat pendaftaran, profil pribadi, dan notifikasi."""
    today = timezone.localdate()
    riwayat_pendaftaran = (
        Pendaftaran.objects.filter(peserta=request.user)
        .select_related('event', 'event__kategori')
        .order_by('-tanggal_daftar')
    )

    registered_event_ids = riwayat_pendaftaran.values_list('event_id', flat=True)
    rekomendasi_events = (
        Event.objects.filter(status=Event.STATUS_APPROVED, tanggal_event__gte=today)
        .exclude(id__in=registered_event_ids)
        .select_related('kategori')
        .order_by('tanggal_event')[:3]
    )

    metrics = {
        'total_terdaftar': riwayat_pendaftaran.count(),
        'event_mendatang': riwayat_pendaftaran.filter(
            event__tanggal_event__gte=today,
            status=Pendaftaran.STATUS_TERDAFTAR,
        ).count(),
        'riwayat_hadir': riwayat_pendaftaran.filter(status=Pendaftaran.STATUS_HADIR).count(),
        'notifikasi_baru': Notifikasi.objects.filter(user=request.user, sudah_dibaca=False).count(),
    }

    recent_notifications = Notifikasi.objects.filter(user=request.user).order_by('-created_at')[:5]
    profile = ensure_user_profile(request.user)

    context = {
        'metrics': metrics,
        'riwayat_pendaftaran': riwayat_pendaftaran,
        'rekomendasi_events': rekomendasi_events,
        'recent_notifications': recent_notifications,
        'profile': profile,
    }
    return render(request, 'dashboard/participant_dashboard.html', context)
