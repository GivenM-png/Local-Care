from django.urls import path, include
from . import views
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('report/', login_required(views.report), name='report'),
    path('dashboard/', login_required(views.dashboard), name='dashboard'),
]