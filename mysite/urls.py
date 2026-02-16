"""
URL configuration for mysite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

# import views from the local 'core' app (not django.views)
from core import views

urlpatterns = [
    # Homepage at root URL
    path('', views.home, name='home'),
    
    path('admin/', admin.site.urls),
    # keep the cookie/session demo views from the core app
    path('setcookie/', views.setCookie, name='setcookie'),
    path('getcookie/', views.getcookie, name='getcookie'),
    path('delcookie/', views.delCookie, name='delcookie'),
    path('setsession/', views.setSession, name='setsession'),
    path('getsession/', views.getSession, name='getsession'),
    path('delsession/', views.delSession, name='delsession'),
    path('popsession/', views.popSession, name='popsession'),
    path('clearsession/', views.clearSession, name='clearsession'),
    path('flushsession/', views.flushSession, name='flushsession'),

    # API for Evaluating Academic Potential (eap)
    path('api/eap/', include('eap.urls')),
]
