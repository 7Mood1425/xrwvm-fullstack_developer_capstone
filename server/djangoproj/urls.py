"""djangoproj URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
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
from django.views.generic import TemplateView
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('djangoapp/', include('djangoapp.urls')),
    path('', TemplateView.as_view(template_name="Home.html")),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# CAPSTONE_CONTACT_ROUTE
from django.urls import path
from django.views.generic import TemplateView

urlpatterns.insert(0, path(
    'contact/',
    TemplateView.as_view(template_name='Contact.html'),
    name='contact'
))

# CAPSTONE_REACT_ROUTES
from django.urls import re_path

urlpatterns += [
    re_path(r'^about/?$', TemplateView.as_view(template_name='About.html')),
    re_path(
        r'^(login|register|dealers|dealer|postreview)(/.*)?$',
        TemplateView.as_view(template_name='index.html')
    ),
]
