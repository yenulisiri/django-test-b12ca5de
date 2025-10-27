from django.urls import path
from . import views

urlpatterns = [
    path('calculations/', views.CalculationList.as_view()),
    path('calculations/<int:pk>/', views.CalculationDetail.as_view()),
    path('calculations/clear/', views.ClearCalculator.as_view())
]