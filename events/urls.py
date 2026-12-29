from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    path('', views.event_list_view, name='list'),
    path('kelola/', views.event_manage_list_view, name='manage_list'),
    path('buat/', views.event_create_view, name='create'),
    path('<slug:slug>/', views.event_detail_view, name='detail'),
    path('<slug:slug>/edit/', views.event_update_view, name='update'),
    path('<slug:slug>/hapus/', views.event_delete_view, name='delete'),
    path('<slug:slug>/daftar/', views.event_register_view, name='register_event'),
    path('<slug:slug>/peserta/', views.event_participants_view, name='participants'),
]
