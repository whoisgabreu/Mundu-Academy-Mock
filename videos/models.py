import uuid
from django.db import models
from django.contrib.auth.models import User


class Video(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pendente'),
        ('uploading', 'Enviando'),
        ('processing', 'Processando'),
        ('ready', 'Pronto'),
        ('error', 'Erro'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    original_file = models.URLField(blank=True)
    hls_manifest = models.URLField(blank=True)
    thumbnail = models.URLField(blank=True)
    duration = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='videos')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    file_size = models.BigIntegerField(default=0)
    r2_key = models.CharField(max_length=500, blank=True)

    class Meta:
        verbose_name = 'Vídeo'
        verbose_name_plural = 'Vídeos'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def r2_base_path(self):
        return f'videos/{self.id}'

    @property
    def duration_display(self):
        if not self.duration:
            return '0:00'
        minutes, seconds = divmod(self.duration, 60)
        hours, minutes = divmod(minutes, 60)
        if hours:
            return f'{hours}:{minutes:02d}:{seconds:02d}'
        return f'{minutes}:{seconds:02d}'


class VideoQuality(models.Model):
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='qualities')
    resolution = models.CharField(max_length=10)
    bitrate = models.IntegerField(default=0)
    manifest_url = models.URLField(blank=True)
    file_size = models.BigIntegerField(default=0)

    class Meta:
        verbose_name = 'Qualidade do Vídeo'
        verbose_name_plural = 'Qualidades dos Vídeos'
        unique_together = ('video', 'resolution')

    def __str__(self):
        return f'{self.video.title} - {self.resolution}'
