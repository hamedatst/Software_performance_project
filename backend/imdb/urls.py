from django.urls import path
from .views import index, step2

urlpatterns = [
    path('', index, name='index'),
    # path('step2', step2, name='step2'),



]