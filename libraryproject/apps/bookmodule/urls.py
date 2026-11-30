from django.urls import path
from . import views

urlpatterns = [
    path('', views.index),
    # <val1> (no type) so non-integers reach the view and get a friendly error
    path('index2/<val1>/', views.index2),
    path('<int:bookId>', views.viewbook),
]
