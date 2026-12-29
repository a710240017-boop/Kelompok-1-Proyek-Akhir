from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_redirect_view, name='index'),
    # Admin Dashboard & Pengelolaan Penuh
    path('admin/', views.admin_dashboard_view, name='admin'),
    path('admin/event/<int:pk>/tinjau/', views.admin_review_event_view, name='admin_review_event'),
    path('admin/pengguna/', views.admin_users_view, name='admin_users'),
    path('admin/pengguna/<int:pk>/ubah/', views.admin_user_update_view, name='admin_user_update'),
    path('admin/kategori/', views.admin_categories_view, name='admin_categories'),
    path('admin/kategori/<int:pk>/edit/', views.admin_category_edit_view, name='admin_category_edit'),
    path('admin/kategori/<int:pk>/hapus/', views.admin_category_delete_view, name='admin_category_delete'),
    path('admin/pendaftaran/', views.admin_registrations_view, name='admin_registrations'),
    path(
        'admin/pendaftaran/<int:pk>/hapus/',
        views.admin_registration_delete_view,
        name='admin_registration_delete',
    ),
    path('admin/pesan/', views.admin_messages_view, name='admin_messages'),
    path(
        'admin/pesan/<int:pk>/baca/',
        views.admin_message_toggle_read_view,
        name='admin_message_read',
    ),
    path(
        'admin/pesan/<int:pk>/hapus/',
        views.admin_message_delete_view,
        name='admin_message_delete',
    ),
    # Organizer & Participant Dashboards
    path('organizer/', views.organizer_dashboard_view, name='organizer'),
    path('participant/', views.participant_dashboard_view, name='participant'),
]
