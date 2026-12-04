from django.urls import include, re_path as url

urlpatterns = [
    url(r'^xqueue/', include('lt_queue.urls')),
]
