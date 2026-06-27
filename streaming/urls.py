from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload, name='stream_upload'),
    path('my-videos/', views.my_videos, name='stream_my_videos'),
    path('<uuid:video_id>/', views.player, name='stream_player'),
]
