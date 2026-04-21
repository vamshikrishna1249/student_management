from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    # API routes
    path('api/', include('students.urls')),
    # Serve frontend
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
]
