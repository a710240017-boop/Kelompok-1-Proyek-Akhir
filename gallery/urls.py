from django.urls import path
from . import views

app_name = 'gallery'

urlpatterns = [
    path('', views.gallery_list_view, name='list'),
    path('tambah/', views.gallery_create_view, name='create'),
    path('<int:pk>/edit/', views.gallery_update_view, name='update'),
    path('<int:pk>/hapus/', views.gallery_delete_view, name='delete'),
]
