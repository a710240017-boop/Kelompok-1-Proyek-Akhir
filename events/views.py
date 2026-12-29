from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from accounts.decorators import organizer_or_admin_required
from accounts.models import Profile, get_user_role
from core.models import Notifikasi
from .forms import EventForm, PendaftaranEventForm
from .models import Event, Kategori, Pendaftaran


def _user_can_manage_event(user, event: Event) -> bool:
    """Memeriksa apakah pengguna merupakan pemilik event atau Admin."""
    if not user.is_authenticated:
        return False
    role = get_user_role(user)
    return role == Profile.ROLE_ADMIN or event.penyelenggara_id == user.id


def event_list_view(request):
    """Halaman publik Daftar Event lengkap dengan Search, Filter Kategori, dan Pagination."""
    queryset = (
        Event.objects.filter(status=Event.STATUS_APPROVED)
        .select_related('kategori', 'penyelenggara')
        .order_by('tanggal_event', 'waktu_mulai', '-created_at')
    )

    search_query = (request.GET.get('q') or '').strip()
    selected_kategori = (request.GET.get('kategori') or '').strip()

    if search_query:
        queryset = queryset.filter(
            Q(judul__icontains=search_query)
            | Q(deskripsi_singkat__icontains=search_query)
            | Q(deskripsi__icontains=search_query)
            | Q(lokasi__icontains=search_query)
            | Q(nama_penyelenggara__icontains=search_query)
        )

    if selected_kategori:
        queryset = queryset.filter(kategori__slug=selected_kategori)

    paginator = Paginator(queryset, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    kategori_list = Kategori.objects.all().order_by('urutan', 'nama')

    context = {
        'page_obj': page_obj,
        'kategori_list': kategori_list,
        'search_query': search_query,
        'selected_kategori': selected_kategori,
        'total_found': paginator.count,
    }
    return render(request, 'events/event_list.html', context)


def event_detail_view(request, slug):
    """Halaman Detail Event beserta status kuota dan formulir pendaftaran peserta."""
    event = get_object_or_404(
        Event.objects.select_related('kategori', 'penyelenggara'),
        slug=slug,
    )

    can_manage = _user_can_manage_event(request.user, event)

    # Event yang belum disetujui hanya dapat dilihat oleh pemilik event atau Admin
    if event.status != Event.STATUS_APPROVED and not can_manage:
        raise Http404('Event tidak ditemukan atau belum dipublikasikan.')

    user_registration = None
    if request.user.is_authenticated:
        user_registration = Pendaftaran.objects.filter(
            event=event,
            peserta=request.user,
        ).first()

    related_events = (
        Event.objects.filter(status=Event.STATUS_APPROVED, kategori=event.kategori)
        .exclude(pk=event.pk)
        .select_related('kategori')
        .order_by('tanggal_event')[:3]
    )

    context = {
        'event': event,
        'can_manage': can_manage,
        'user_registration': user_registration,
        'pendaftaran_form': PendaftaranEventForm(),
        'related_events': related_events,
    }
    return render(request, 'events/event_detail.html', context)


@organizer_or_admin_required
def event_manage_list_view(request):
    """Halaman Pengelolaan Event (Read dalam CRUD) sesuai kepemilikan data & hak akses."""
    role = get_user_role(request.user)
    if role == Profile.ROLE_ADMIN:
        queryset = Event.objects.select_related('kategori', 'penyelenggara').order_by('-created_at')
    else:
        queryset = (
            Event.objects.filter(penyelenggara=request.user)
            .select_related('kategori', 'penyelenggara')
            .order_by('-created_at')
        )

    status_filter = (request.GET.get('status') or '').strip()
    search_query = (request.GET.get('q') or '').strip()

    if status_filter in (Event.STATUS_PENDING, Event.STATUS_APPROVED, Event.STATUS_REJECTED):
        queryset = queryset.filter(status=status_filter)
    if search_query:
        queryset = queryset.filter(
            Q(judul__icontains=search_query) | Q(nama_penyelenggara__icontains=search_query)
        )

    paginator = Paginator(queryset, 8)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'search_query': search_query,
        'is_admin_view': role == Profile.ROLE_ADMIN,
    }
    return render(request, 'events/event_manage_list.html', context)


@organizer_or_admin_required
def event_create_view(request):
    """Pembuatan Event baru oleh Organizer (menunggu persetujuan Admin) atau Admin."""
    role = get_user_role(request.user)

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, user_role=role)
        if form.is_valid():
            event = form.save(commit=False)
            event.penyelenggara = request.user
            if role == Profile.ROLE_ADMIN:
                event.status = Event.STATUS_APPROVED
            else:
                # Event baru dari Organizer wajib menunggu persetujuan Admin
                event.status = Event.STATUS_PENDING
                event.is_featured = False
            event.save()

            if event.status == Event.STATUS_PENDING:
                Notifikasi.kirim_ke_admin(
                    judul='Pengajuan Event Baru Menunggu Persetujuan',
                    pesan=(
                        f'Organizer "{request.user.username}" mengajukan event "{event.judul}". '
                        'Silakan tinjau melalui Dashboard Admin.'
                    ),
                    tipe=Notifikasi.TIPE_INFO,
                    tautan='/dashboard/admin/',
                )
                messages.success(
                    request,
                    f'Event "{event.judul}" berhasil disimpan dan sedang menunggu persetujuan Admin.',
                )
            else:
                messages.success(
                    request,
                    f'Event "{event.judul}" berhasil dibuat dan langsung dipublikasikan.',
                )
            return redirect('events:detail', slug=event.slug)
        messages.error(request, 'Gagal menyimpan event. Periksa kembali kolom yang ditandai.')
    else:
        initial = {}
        profile = getattr(request.user, 'profile', None)
        if profile and profile.institusi:
            initial['nama_penyelenggara'] = profile.institusi
        form = EventForm(initial=initial, user_role=role)

    return render(
        request,
        'events/event_form.html',
        {'form': form, 'is_edit': False, 'user_role': role},
    )


@organizer_or_admin_required
def event_update_view(request, slug):
    """Pembaruan data Event dengan validasi kepemilikan data."""
    event = get_object_or_404(Event, slug=slug)
    if not _user_can_manage_event(request.user, event):
        raise PermissionDenied('Anda hanya diizinkan mengubah event milik Anda sendiri.')

    role = get_user_role(request.user)

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event, user_role=role)
        if form.is_valid():
            updated_event = form.save(commit=False)
            # Jika Organizer memperbaiki event yang sebelumnya ditolak, ajukan ulang ke status pending
            if role == Profile.ROLE_ORGANIZER and event.status == Event.STATUS_REJECTED:
                updated_event.status = Event.STATUS_PENDING
                Notifikasi.kirim_ke_admin(
                    judul='Pengajuan Ulang Event oleh Organizer',
                    pesan=f'Event "{updated_event.judul}" telah diperbarui dan diajukan ulang untuk ditinjau.',
                    tipe=Notifikasi.TIPE_INFO,
                    tautan='/dashboard/admin/',
                )
            updated_event.save()
            messages.success(request, f'Perubahan pada event "{updated_event.judul}" berhasil disimpan.')
            return redirect('events:detail', slug=updated_event.slug)
        messages.error(request, 'Gagal memperbarui event. Mohon periksa kembali input formulir.')
    else:
        form = EventForm(instance=event, user_role=role)

    return render(
        request,
        'events/event_form.html',
        {'form': form, 'event': event, 'is_edit': True, 'user_role': role},
    )


@organizer_or_admin_required
def event_delete_view(request, slug):
    """Penghapusan Event dengan halaman konfirmasi dan validasi kepemilikan."""
    event = get_object_or_404(Event, slug=slug)
    if not _user_can_manage_event(request.user, event):
        raise PermissionDenied('Anda hanya diizinkan menghapus event milik Anda sendiri.')

    if request.method == 'POST':
        judul = event.judul
        event.delete()
        messages.success(request, f'Event "{judul}" telah berhasil dihapus.')
        return redirect('events:manage_list')

    return render(request, 'events/event_confirm_delete.html', {'event': event})


@login_required
def event_register_view(request, slug):
    """
    Alur pendaftaran peserta ke sebuah Event dengan pemeriksaan lengkap dan
    transaksi database atomik (select_for_update) untuk menjaga konsistensi kapasitas.
    """
    if request.method != 'POST':
        return redirect('events:detail', slug=slug)

    role = get_user_role(request.user)
    if role != Profile.ROLE_PARTICIPANT:
        messages.warning(
            request,
            'Fitur pendaftaran peserta dikhususkan bagi akun dengan peran Participant.',
        )
        return redirect('events:detail', slug=slug)

    event_initial = get_object_or_404(Event, slug=slug)
    form = PendaftaranEventForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Data catatan pendaftaran tidak valid.')
        return redirect('events:detail', slug=slug)

    motivasi = (form.cleaned_data.get('motivasi') or '').strip()

    try:
        with transaction.atomic():
            locked_event = Event.objects.select_for_update().get(pk=event_initial.pk)

            # 1. Periksa status persetujuan event
            if locked_event.status != Event.STATUS_APPROVED:
                messages.error(request, 'Event ini belum disetujui sehingga belum membuka pendaftaran.')
                return redirect('events:detail', slug=slug)

            # 2. Cegah pendaftaran ganda oleh peserta yang sama
            existing = Pendaftaran.objects.filter(
                event=locked_event,
                peserta=request.user,
            ).first()
            if existing is not None:
                messages.warning(
                    request,
                    f'Anda sudah terdaftar pada event ini dengan kode {existing.kode_tiket}.',
                )
                return redirect('events:detail', slug=slug)

            # 3. Periksa batas waktu pendaftaran
            if timezone.now() > locked_event.batas_pendaftaran:
                messages.error(
                    request,
                    'Maaf, batas waktu pendaftaran untuk event ini telah berakhir.',
                )
                return redirect('events:detail', slug=slug)

            # 4. Periksa ketersediaan kuota kapasitas secara konsisten di dalam transaksi
            terisi = Pendaftaran.objects.filter(
                event=locked_event,
                status__in=[Pendaftaran.STATUS_TERDAFTAR, Pendaftaran.STATUS_HADIR],
            ).count()
            if terisi >= locked_event.kapasitas:
                messages.error(
                    request,
                    'Maaf, kapasitas peserta untuk event ini sudah penuh.',
                )
                return redirect('events:detail', slug=slug)

            # 5. Simpan pendaftaran ke database
            pendaftaran = Pendaftaran.objects.create(
                event=locked_event,
                peserta=request.user,
                status=Pendaftaran.STATUS_TERDAFTAR,
                motivasi=motivasi,
            )

    except IntegrityError:
        messages.warning(request, 'Anda sudah terdaftar pada event ini.')
        return redirect('events:detail', slug=slug)

    # 6. Kirim notifikasi internal ke peserta dan penyelenggara
    Notifikasi.kirim(
        user=request.user,
        judul=f'Terdaftar pada {locked_event.judul}',
        pesan=(
            f'Pendaftaran Anda berhasil disimpan dengan kode tiket {pendaftaran.kode_tiket}. '
            f'Jadwal kegiatan: {locked_event.tanggal_event.strftime("%d/%m/%Y")}.'
        ),
        tipe=Notifikasi.TIPE_SUCCESS,
        tautan='/dashboard/participant/',
    )
    Notifikasi.kirim(
        user=locked_event.penyelenggara,
        judul='Peserta Baru Mendaftar Event',
        pesan=(
            f'{request.user.get_full_name() or request.user.username} mendaftar pada '
            f'event "{locked_event.judul}".'
        ),
        tipe=Notifikasi.TIPE_INFO,
        tautan=f'/events/{locked_event.slug}/peserta/',
    )

    messages.success(
        request,
        f'Berhasil mendaftar event! Kode pendaftaran Anda: {pendaftaran.kode_tiket}.',
    )
    return redirect('events:detail', slug=slug)


@organizer_or_admin_required
def event_participants_view(request, slug):
    """Melihat dan memperbarui kehadiran peserta pada event milik Organizer atau oleh Admin."""
    event = get_object_or_404(Event.objects.select_related('kategori', 'penyelenggara'), slug=slug)
    if not _user_can_manage_event(request.user, event):
        raise PermissionDenied('Anda hanya dapat melihat daftar peserta pada event milik Anda sendiri.')

    if request.method == 'POST':
        pendaftaran_id = request.POST.get('pendaftaran_id')
        new_status = request.POST.get('status')
        valid_statuses = {choice[0] for choice in Pendaftaran.STATUS_CHOICES}
        if pendaftaran_id and new_status in valid_statuses:
            reg = get_object_or_404(Pendaftaran, pk=pendaftaran_id, event=event)
            reg.status = new_status
            reg.save(update_fields=['status'])
            messages.success(
                request,
                f'Status peserta {reg.peserta.username} diperbarui menjadi "{reg.get_status_display()}".',
            )
            return redirect('events:participants', slug=event.slug)

    peserta_qs = (
        Pendaftaran.objects.filter(event=event)
        .select_related('peserta', 'peserta__profile')
        .order_by('-tanggal_daftar')
    )
    search_query = (request.GET.get('q') or '').strip()
    if search_query:
        peserta_qs = peserta_qs.filter(
            Q(peserta__username__icontains=search_query)
            | Q(peserta__first_name__icontains=search_query)
            | Q(peserta__last_name__icontains=search_query)
            | Q(peserta__email__icontains=search_query)
            | Q(kode_tiket__icontains=search_query)
        )

    paginator = Paginator(peserta_qs, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'event': event,
        'page_obj': page_obj,
        'search_query': search_query,
        'status_choices': Pendaftaran.STATUS_CHOICES,
    }
    return render(request, 'events/event_participants.html', context)
