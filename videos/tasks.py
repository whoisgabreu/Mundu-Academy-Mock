import os
import subprocess
import tempfile
import logging
from celery import shared_task
from django.conf import settings

logger = logging.getLogger(__name__)

HLS_QUALITIES = [
    {'resolution': '720p', 'height': 720, 'bitrate': '2500k', 'audio_bitrate': '128k'},
    {'resolution': '480p', 'height': 480, 'bitrate': '1000k', 'audio_bitrate': '96k'},
]


@shared_task(bind=True, max_retries=3)
def process_video(self, video_id):
    from .models import Video, VideoQuality
    from .r2_storage import get_r2_client, upload_file_to_r2

    try:
        video = Video.objects.get(id=video_id)
        video.status = 'processing'
        video.save()

        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, 'original')
            client = get_r2_client()
            client.download_file(settings.R2_BUCKET_NAME, video.r2_key, input_path)

            duration = _get_duration(input_path)
            video.duration = int(float(duration))

            thumb_path = os.path.join(tmpdir, 'thumb.jpg')
            _generate_thumbnail(input_path, thumb_path)
            thumb_key = f'{video.r2_base_path}/thumb.jpg'
            upload_file_to_r2(thumb_path, thumb_key, 'image/jpeg')
            video.thumbnail = f'{settings.R2_PUBLIC_URL}/{thumb_key}'

            master_lines = ['#EXTM3U', '#EXT-X-VERSION:3', '']

            for quality in HLS_QUALITIES:
                res = quality['resolution']
                quality_dir = os.path.join(tmpdir, res)
                os.makedirs(quality_dir, exist_ok=True)

                _transcode_to_hls(input_path, quality_dir, quality)

                r2_prefix = f'{video.r2_base_path}/{res}'

                for fname in os.listdir(quality_dir):
                    fpath = os.path.join(quality_dir, fname)
                    ct = 'application/vnd.apple.mpegurl' if fname.endswith('.m3u8') else 'video/MP2T'
                    upload_file_to_r2(fpath, f'{r2_prefix}/{fname}', ct)

                manifest_url = f'{settings.R2_PUBLIC_URL}/{r2_prefix}/playlist.m3u8'
                VideoQuality.objects.update_or_create(
                    video=video,
                    resolution=res,
                    defaults={
                        'bitrate': int(quality['bitrate'].replace('k', '')) * 1000,
                        'manifest_url': manifest_url,
                    },
                )

                bandwidth = int(quality['bitrate'].replace('k', '')) * 1000
                h = quality['height']
                master_lines.append(
                    f'#EXT-X-STREAM-INF:BANDWIDTH={bandwidth},'
                    f'RESOLUTION={int(h * 16 / 9)}x{h}'
                )
                master_lines.append(f'{res}/playlist.m3u8')
                master_lines.append('')

            master_path = os.path.join(tmpdir, 'master.m3u8')
            with open(master_path, 'w') as f:
                f.write('\n'.join(master_lines))

            master_key = f'{video.r2_base_path}/master.m3u8'
            upload_file_to_r2(master_path, master_key, 'application/vnd.apple.mpegurl')
            video.hls_manifest = f'{settings.R2_PUBLIC_URL}/{master_key}'

            video.status = 'ready'
            video.save()

        logger.info(f'Video {video_id} processed successfully')

    except Exception as exc:
        logger.error(f'Error processing video {video_id}: {exc}')
        try:
            video = Video.objects.get(id=video_id)
            video.status = 'error'
            video.save()
        except Video.DoesNotExist:
            pass
        raise self.retry(exc=exc, countdown=60)


def _get_duration(input_path):
    result = subprocess.run(
        [
            'ffprobe', '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            input_path,
        ],
        capture_output=True, text=True,
    )
    return result.stdout.strip() or '0'


def _generate_thumbnail(input_path, output_path):
    subprocess.run(
        [
            'ffmpeg', '-i', input_path,
            '-ss', '00:00:02',
            '-vframes', '1',
            '-vf', 'scale=640:-1',
            '-y', output_path,
        ],
        capture_output=True,
    )


def _transcode_to_hls(input_path, output_dir, quality):
    playlist_path = os.path.join(output_dir, 'playlist.m3u8')
    segment_path = os.path.join(output_dir, 'segment_%03d.ts')

    subprocess.run(
        [
            'ffmpeg', '-i', input_path,
            '-vf', f'scale=-2:{quality["height"]}',
            '-c:v', 'libx264', '-preset', 'fast',
            '-b:v', quality['bitrate'],
            '-c:a', 'aac', '-b:a', quality['audio_bitrate'],
            '-f', 'hls',
            '-hls_time', '6',
            '-hls_list_size', '0',
            '-hls_segment_filename', segment_path,
            '-y', playlist_path,
        ],
        capture_output=True,
        check=True,
    )
