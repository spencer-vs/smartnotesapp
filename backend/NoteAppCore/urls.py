from django.urls import path
from . import views
from .views import RegisterView, UserView, ComplaintView
# from rest_framework_simplejwt.views import (
#     TokenObtainPairView,
    
# )
from .views import CustomTokenObtainPairView

urlpatterns = [
    path('token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', views.CustomTokenRefreshView.as_view(), name='token_refresh'),
    path("register/", RegisterView.as_view(), name='register'),
    path("user/", UserView.as_view()),
    path("complaints/", ComplaintView.as_view(), name="submit_complaint"),
]
