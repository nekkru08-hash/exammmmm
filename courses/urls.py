from django.urls import path
from . import views
urlpatterns = [
    path('',views.home, name = 'home'),
    path('course-create/', views.course_create, name='course-create'),
    path('course-update/<int:pk>/', views.course_update, name='course-update'),
    path('course/<int:pk>/', views.course_detail, name='course-detail'),
    path('course-delete/<int:pk>/', views.course_delete, name='course-delete'),
    path('course-open/<int:pk>/', views.course_open, name='course-open'),
]
