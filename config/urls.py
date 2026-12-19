from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('panel/', RedirectView.as_view(url='/admin/')),
    path('items/', include('items.urls')),
    path('i-need/', include('needs.urls')),
    path('', include('accounts.urls')),
    path('', include('borrowing.urls')),
    path('', include('feedback.urls')),
    path('', include('core.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = 'core.views.not_found'
