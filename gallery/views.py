from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from accounts.decorators import organizer_or_admin_required
from accounts.models import Profile, get_user_role
from .forms import GaleriForm
from .models import Galeri


def _can_manage_gallery_item(user, item: Galeri) -> bool:
    if not user.is_authenticated:
        return False
    role = get_user_role(user)
    return role == Profile.ROLE_ADMIN or item.diunggah_oleh_id == user.id


def gallery_list_view(request):
    """Halaman Galeri publik yang menampilkan dokumentasi kegiatan beserta placeholder rapi."""
    queryset = Galeri.objects.select_related('event', 'diunggah_oleh').order_by('-created_at')
    search_query = (request.GET.get('q') or '').strip()
    if search_query:
        queryset = queryset.filter(
            Q(judul__icontains=search_query)
            | Q(keterangan__icontains=search_query)
            | Q(event__judul__icontains=search_query)
        )

    paginator = Paginator(queryset, 6)
    page_obj = paginator.get_page(request.GET.get('page'))

    role = get_user_role(request.user) if request.user.is_authenticated else ''
    can_upload = role in (Profile.ROLE_ADMIN, Profile.ROLE_ORGANIZER)

    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'can_upload': can_upload,
    }
    return render(request, 'gallery/gallery_list.html', context)


@organizer_or_admin_required
def gallery_create_view(request):
    """Tambah dan unggah dokumentasi foto baru ke Galeri."""
    if request.method == 'POST':
        form = GaleriForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            item = form.save(commit=False)
            item.diunggah_oleh = request.user
            item.save()
            messages.success(request, f'Dokumentasi "{item.judul}" berhasil ditambahkan ke galeri.')
            return redirect('gallery:list')
        messages.error(request, 'Gagal menyimpan dokumentasi galeri. Periksa kembali isian Anda.')
    else:
        form = GaleriForm(user=request.user)

    return render(request, 'gallery/gallery_form.html', {'form': form, 'is_edit': False})


@organizer_or_admin_required
def gallery_update_view(request, pk):
    """Edit judul, keterangan, atau file foto dokumentasi Galeri sesuai kepemilikan."""
    item = get_object_or_404(Galeri, pk=pk)
    if not _can_manage_gallery_item(request.user, item):
        raise PermissionDenied('Anda hanya dapat mengubah dokumentasi galeri milik Anda sendiri.')

    if request.method == 'POST':
        if request.POST.get('hapus_foto_lama') == '1' and item.foto:
            item.foto.delete(save=False)
            item.foto = None
        form = GaleriForm(request.POST, request.FILES, instance=item, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f'Dokumentasi "{item.judul}" berhasil diperbarui.')
            return redirect('gallery:list')
        messages.error(request, 'Gagal memperbarui dokumentasi galeri.')
    else:
        form = GaleriForm(instance=item, user=request.user)

    return render(
        request,
        'gallery/gallery_form.html',
        {'form': form, 'item': item, 'is_edit': True},
    )


@organizer_or_admin_required
def gallery_delete_view(request, pk):
    """Hapus dokumentasi Galeri dengan halaman konfirmasi dan validasi kepemilikan."""
    item = get_object_or_404(Galeri, pk=pk)
    if not _can_manage_gallery_item(request.user, item):
        raise PermissionDenied('Anda hanya dapat menghapus dokumentasi galeri milik Anda sendiri.')

    if request.method == 'POST':
        judul = item.judul
        if item.foto:
            item.foto.delete(save=False)
        item.delete()
        messages.success(request, f'Dokumentasi "{judul}" berhasil dihapus dari galeri.')
        return redirect('gallery:list')

    return render(request, 'gallery/gallery_confirm_delete.html', {'item': item})
