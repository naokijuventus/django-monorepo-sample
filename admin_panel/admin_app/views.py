from django.shortcuts import render, redirect, get_object_or_404
from shared_models.models import SharedUser
from .models import Inquiry


def user_list(request):
    query = request.GET.get('q', '')
    users = SharedUser.objects.filter(is_active=True)
    if query:
        users = users.filter(display_name__icontains=query)
    return render(request, 'admin_app/user_list.html', {'users': users, 'query': query})


def user_detail(request, pk):
    user = get_object_or_404(SharedUser, pk=pk)
    inquiries = Inquiry.objects.filter(user=user)
    return render(request, 'admin_app/user_detail.html', {'user': user, 'inquiries': inquiries})


def user_edit(request, pk):
    user = get_object_or_404(SharedUser, pk=pk)
    if request.method == 'POST':
        user.display_name = request.POST['display_name']
        user.email = request.POST.get('email', '')
        user.phone_number = request.POST.get('phone_number', '')
        user.save()
        return redirect('admin_user_detail', pk=user.pk)
    return render(request, 'admin_app/user_edit.html', {'user': user})


def user_deactivate(request, pk):
    user = get_object_or_404(SharedUser, pk=pk)
    if request.method == 'POST':
        user.is_active = False
        user.save()
        return redirect('admin_user_list')
    return render(request, 'admin_app/user_deactivate.html', {'user': user})


def inquiry_list(request):
    status_filter = request.GET.get('status', '')
    inquiries = Inquiry.objects.select_related('user').all()
    if status_filter:
        inquiries = inquiries.filter(status=status_filter)
    return render(request, 'admin_app/inquiry_list.html', {
        'inquiries': inquiries, 'status_filter': status_filter, 'status_choices': Inquiry.Status.choices,
    })


def inquiry_create(request):
    if request.method == 'POST':
        user = get_object_or_404(SharedUser, pk=request.POST['user_id'])
        Inquiry.objects.create(user=user, subject=request.POST['subject'], body=request.POST['body'])
        return redirect('inquiry_list')
    users = SharedUser.objects.filter(is_active=True)
    return render(request, 'admin_app/inquiry_create.html', {'users': users})


def inquiry_detail(request, pk):
    inquiry = get_object_or_404(Inquiry.objects.select_related('user'), pk=pk)
    if request.method == 'POST':
        inquiry.status = request.POST['status']
        inquiry.operator_name = request.POST.get('operator_name', '')
        inquiry.note = request.POST.get('note', '')
        inquiry.save()
        return redirect('inquiry_detail', pk=inquiry.pk)
    return render(request, 'admin_app/inquiry_detail.html', {
        'inquiry': inquiry, 'status_choices': Inquiry.Status.choices,
    })
