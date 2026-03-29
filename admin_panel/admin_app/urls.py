from django.urls import path
from . import views

urlpatterns = [
    path('users/', views.user_list, name='admin_user_list'),
    path('users/<int:pk>/', views.user_detail, name='admin_user_detail'),
    path('users/<int:pk>/edit/', views.user_edit, name='admin_user_edit'),
    path('users/<int:pk>/deactivate/', views.user_deactivate, name='admin_user_deactivate'),
    path('inquiries/', views.inquiry_list, name='inquiry_list'),
    path('inquiries/create/', views.inquiry_create, name='inquiry_create'),
    path('inquiries/<int:pk>/', views.inquiry_detail, name='inquiry_detail'),
]
