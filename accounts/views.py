from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from core.models import Notifikasi
from .forms import (
    LoginForm,
    ProfileUpdateForm,
    RegisterForm,
    StyledPasswordChangeForm,
    UserUpdateForm,
)
from .models import ensure_user_profile


def register_view(request):
    """Registrasi akun baru (Participant / Organizer; akun Admin ditolak secara ketat)."""
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Notifikasi.kirim(
                user=user,
                judul='Selamat Datang di EventKita.id!',
                pesan=(
                    'Akun Anda berhasil dibuat. Jelajahi berbagai seminar, workshop, dan kompetisi '
                    'kampus melalui halaman Daftar Event.'
                ),
                tipe=Notifikasi.TIPE_SUCCESS,
                tautan='/events/',
            )
            login(request, user)
            messages.success(
                request,
                f'Registrasi berhasil! Selamat datang di EventKita.id, {user.first_name or user.username}.',
            )
            return redirect('dashboard:index')
        messages.error(request, 'Mohon periksa kembali isian formulir registrasi Anda.')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Autentikasi pengguna dan pengalihan otomatis menuju dashboard sesuai role."""
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    next_url = request.GET.get('next') or request.POST.get('next') or ''

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            ensure_user_profile(user)
            login(request, user)
            messages.success(
                request,
                f'Berhasil masuk sebagai {user.get_full_name() or user.username}.',
            )
            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('dashboard:index')
        messages.error(request, 'Username atau kata sandi tidak sesuai. Silakan coba lagi.')
    else:
        form = LoginForm(request)

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


def logout_view(request):
    """Keluar dari sesi akun dengan proteksi CSRF pada metode POST."""
    if not request.user.is_authenticated:
        return redirect('core:home')

    if request.method == 'POST':
        logout(request)
        messages.info(request, 'Anda telah keluar dari akun EventKita.id.')
        return redirect('core:home')

    return render(request, 'accounts/logout_confirm.html')


@login_required
def profile_view(request):
    """Halaman lihat dan ubah profil pengguna sendiri."""
    profile = ensure_user_profile(request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profil Anda berhasil diperbarui.')
            return redirect('accounts:profile')
        messages.error(request, 'Terdapat kesalahan pada data profil yang dimasukkan.')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def password_change_view(request):
    """Halaman ubah kata sandi pengguna yang sedang login."""
    if request.method == 'POST':
        form = StyledPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Kata sandi Anda berhasil diperbarui.')
            return redirect('accounts:profile')
        messages.error(request, 'Gagal memperbarui kata sandi. Periksa kembali input Anda.')
    else:
        form = StyledPasswordChangeForm(request.user)

    return render(request, 'accounts/password_change.html', {'form': form})
