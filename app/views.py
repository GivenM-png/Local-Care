from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Issue, Notification, UserProfile


@login_required
def report(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    if not profile:
        profile = UserProfile.objects.filter(email=request.user.email).first()
        if profile:
            profile.user = request.user
            profile.save()
        else:
            profile = UserProfile.objects.create(
                user=request.user,
                name=request.user.get_full_name() or request.user.username,
                email=request.user.email,
                role='Resident'
            )

    if request.method == 'POST':
        full_name = request.POST.get('fullName', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        service = request.POST.get('service', '').strip()
        location = request.POST.get('location', '').strip()
        date = request.POST.get('date')
        time = request.POST.get('time')
        description = request.POST.get('description', '').strip()
        picture = request.FILES.get('picture')

        if full_name and email and service and location and date and time and description:
            issue = Issue.objects.create(
                full_name=full_name,
                email=email,
                phone=phone,
                service=service,
                location=location,
                date=date,
                time=time,
                description=description,
                picture=picture,
                submitted_by=request.user,
            )

            Notification.objects.create(
                user=request.user,
                message=f'Your report "{service}" has been submitted successfully. Reference: {issue.reference_number}',
                level='info',
            )

            if profile.user != request.user:
                profile.user = request.user
            profile.name = full_name
            profile.email = email
            profile.phone = phone
            profile.role = profile.role or 'Resident'
            profile.save()

            messages.success(request, f'Report submitted successfully! Reference: {issue.reference_number}')
            return redirect('dashboard')

        messages.error(request, 'Please fill all required fields.')
        return render(request, 'report.html', {'error_message': 'Please fill required fields.', 'user_profile': profile})

    return render(request, 'report.html', {'user_profile': profile})


@login_required
def dashboard(request):
    issues = Issue.objects.filter(submitted_by=request.user).order_by('-created_at')
    total_issues = issues.count()
    resolved_issues = issues.filter(status=Issue.STATUS_RESOLVED).count()
    pending_issues = issues.filter(status=Issue.STATUS_PENDING).count()

    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')[:20]

    try:
        user_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        user_profile = UserProfile.objects.create(
            user=request.user,
            name=request.user.username,
            email=request.user.email,
            role='Resident'
        )

    context = {
        'issues': issues,
        'total_issues': total_issues,
        'resolved_issues': resolved_issues,
        'pending_issues': pending_issues,
        'notifications': notifications,
        'user': user_profile,
    }
    return render(request, 'dashboard.html', context)
