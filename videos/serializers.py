from rest_framework import serializers
from .models import Video, VideoQuality


class VideoQualitySerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoQuality
        fields = ['resolution', 'bitrate', 'manifest_url', 'file_size']


class VideoSerializer(serializers.ModelSerializer):
    qualities = VideoQualitySerializer(many=True, read_only=True)
    duration_display = serializers.ReadOnlyField()

    class Meta:
        model = Video
        fields = [
            'id', 'title', 'description', 'original_file', 'hls_manifest',
            'thumbnail', 'duration', 'duration_display', 'status',
            'uploaded_by', 'created_at', 'updated_at', 'file_size',
            'qualities',
        ]
        read_only_fields = [
            'id', 'hls_manifest', 'thumbnail', 'duration', 'status',
            'created_at', 'updated_at', 'file_size', 'original_file',
        ]


class VideoUploadSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True, default='')
    filename = serializers.CharField(max_length=255)
    content_type = serializers.CharField(max_length=100)
    file_size = serializers.IntegerField(min_value=1)
