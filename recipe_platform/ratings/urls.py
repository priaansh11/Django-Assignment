from django.urls import path
from .views import RatingCreateView, RatingListView

urlpatterns = [
    path('', RatingCreateView.as_view(), name='rating-create'),
    path('list/', RatingListView.as_view(), name='rating-list'),
]
