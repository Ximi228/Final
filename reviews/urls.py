from django.urls import path
from . import views

urlpatterns = [
    path('', views.course_list, name='course_list'),
    path('courses/<int:pk>/', views.course_detail, name='course_detail'),
    path('courses/<int:pk>/review/', views.add_review, name='add_review'),
    path('reviews/<int:pk>/like/', views.like_review, name='like_review'),
    path('favorite/<int:pk>/', views.toggle_favorite, name='toggle_favorite'),
    path('compare/', views.compare, name='compare'),
    path('signup/', views.signup, name='signup'),
    path('my/favorites/', views.my_favorites, name='my_favorites'),
    path('faq/<int:course_id>/add/', views.add_faq, name='add_faq'),
    path('faq/<int:faq_id>/answer/', views.answer_faq, name='answer_faq'),
    path('courses/add/', views.course_create, name='course_create'),
]
