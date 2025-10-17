from django.urls import path
from . import views

urlpatterns = [
    path('', views.record_view, name='record'),
    path('transcribe/', views.transcribe_audio, name='transcribe_audio'),
]
