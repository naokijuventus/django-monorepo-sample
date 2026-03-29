from django.shortcuts import render, redirect, get_object_or_404
from shared_models.models import SharedUser
from .models import Post


def user_list(request):
    users = SharedUser.objects.filter(is_active=True)
    return render(request, 'webapp_app/user_list.html', {'users': users})


def user_create(request):
    if request.method == 'POST':
        SharedUser.objects.create(
            user_id=request.POST['user_id'],
            display_name=request.POST['display_name'],
            email=request.POST.get('email', ''),
            phone_number=request.POST.get('phone_number', ''),
        )
        return redirect('user_list')
    return render(request, 'webapp_app/user_create.html')


def post_list(request):
    posts = Post.objects.select_related('user').all()
    return render(request, 'webapp_app/post_list.html', {'posts': posts})


def post_create(request):
    if request.method == 'POST':
        user = get_object_or_404(SharedUser, pk=request.POST['user_id'])
        Post.objects.create(user=user, title=request.POST['title'], body=request.POST['body'])
        return redirect('post_list')
    users = SharedUser.objects.filter(is_active=True)
    return render(request, 'webapp_app/post_create.html', {'users': users})
