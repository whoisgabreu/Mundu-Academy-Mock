from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from videos.models import Video


@login_required(login_url='/login')
def player(request, video_id):
    video = get_object_or_404(Video, id=video_id, status='ready')
    qualities = video.qualities.all()
    return render(request, 'streaming/player.html', {
        'request': request,
        'video': video,
        'qualities': qualities,
    })


@login_required(login_url='/login')
def upload(request):
    return render(request, 'streaming/upload.html', {'request': request})


@login_required(login_url='/login')
def my_videos(request):
    videos = Video.objects.filter(uploaded_by=request.user)
    return render(request, 'streaming/my_videos.html', {
        'request': request,
        'videos': videos,
    })
