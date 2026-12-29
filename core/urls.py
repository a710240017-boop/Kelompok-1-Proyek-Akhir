from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('tentang-kami/', views.about_view, name='about'),
    path('notifikasi/', views.notifikasi_list_view, name='notifikasi_list'),
    path('notifikasi/<int:pk>/baca/', views.notifikasi_baca_view, name='notifikasi_baca'),
    path('notifikasi/baca-semua/', views.notifikasi_baca_semua_view, name='notifikasi_baca_semua'),
]
