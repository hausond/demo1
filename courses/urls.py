from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('cabinet/', views.cabinet, name='cabinet'),
    path('application/new/', views.create_application, name='create_application'),
    path('application/<int:pk>/review/', views.add_review, name='add_review'),
    path('manage/login/', views.admin_login, name='admin_login'),
    path('manage/logout/', views.admin_logout, name='admin_logout'),
    path('manage/', views.admin_panel, name='admin_panel'),
    path('manage/<int:pk>/status/', views.change_status, name='change_status'),
]
