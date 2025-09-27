# dv_project/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # map toàn bộ app charts ra root; charts.urls sẽ định nghĩa '' -> dashboard
    path('', include('charts.urls')),
]
