from django.urls import path
from . import views

app_name = 'news'

urlpatterns = [
    path('', views.news_list, name='list'),
    path('news/<int:pk>/', views.news_detail, name='detail'),
    path('create/', views.news_create, name='create'),
    path('news/<int:pk>/update/', views.news_update, name='update'),
    path('news/<int:pk>/delete/', views.news_delete, name='delete'),
    path('logout/', views.logout_view, name='logout'),
]
