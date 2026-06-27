from django.contrib import admin
from .models import Video, VideoQuality


class VideoQualityInline(admin.TabularInline):
    model = VideoQuality
    extra = 0
    readonly_fields = ('resolution', 'bitrate', 'manifest_url', 'file_size')


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'duration_display', 'uploaded_by', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at')
    inlines = [VideoQualityInline]
