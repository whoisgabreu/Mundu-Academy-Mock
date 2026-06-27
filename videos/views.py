import os
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Video
from .serializers import VideoSerializer, VideoUploadSerializer
from .r2_storage import generate_presigned_upload_url, generate_presigned_download_url


class VideoViewSet(viewsets.ModelViewSet):
    serializer_class = VideoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Video.objects.filter(uploaded_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def request_upload_url(request):
    serializer = VideoUploadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    video = Video.objects.create(
        title=data['title'],
        description=data.get('description', ''),
        file_size=data['file_size'],
        status='uploading',
        uploaded_by=request.user,
    )

    ext = os.path.splitext(data['filename'])[1]
    r2_key = f'{video.r2_base_path}/original{ext}'
    video.r2_key = r2_key
    video.save()

    upload_url = generate_presigned_upload_url(r2_key, data['content_type'])

    return Response({
        'video_id': str(video.id),
        'upload_url': upload_url,
        'r2_key': r2_key,
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def confirm_upload(request, video_id):
    video = Video.objects.get(id=video_id, uploaded_by=request.user)

    if video.status != 'uploading':
        return Response(
            {'error': 'Vídeo não está em estado de upload'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    video.status = 'processing'
    video.original_file = f'{video.r2_key}'
    video.save()

    from .tasks import process_video
    process_video.delay(str(video.id))

    return Response({
        'video_id': str(video.id),
        'status': 'processing',
        'message': 'Upload confirmado. Processamento iniciado.',
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def video_status(request, video_id):
    video = Video.objects.get(id=video_id, uploaded_by=request.user)
    return Response({
        'video_id': str(video.id),
        'status': video.status,
        'title': video.title,
        'hls_manifest': video.hls_manifest,
        'thumbnail': video.thumbnail,
        'duration': video.duration,
    })
