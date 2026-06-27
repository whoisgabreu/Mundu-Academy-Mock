from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'', views.VideoViewSet, basename='video')

urlpatterns = [
    path('upload/', views.request_upload_url, name='video_upload_url'),
    path('<uuid:video_id>/confirm/', views.confirm_upload, name='video_confirm_upload'),
    path('<uuid:video_id>/status/', views.video_status, name='video_status'),
    path('', include(router.urls)),
]
