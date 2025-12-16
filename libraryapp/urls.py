from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add/', views.add_book, name='add_book'),
    path('author/', views.list_by_author, name='list_by_author'),
    path('count/', views.count_copies, name='count_copies'),
    path('return/', views.return_book, name='return_book'),
    path('not_returned/', views.not_returned, name='not_returned'),
    path('logout/', views.logout_view, name='logout'),
]
