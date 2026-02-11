from collections import UserList

from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import *

urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('teachers/', TeacherList.as_view()),
    path('teachers/<int:pk>/', TeacherRetrieveUpdateDestroy.as_view()),
    path('students/', StudentList.as_view()),
    path('students/<int:pk>/', StudentRetrieveUpdateDestroy.as_view()),
    path('admins/',AdminList.as_view()),
    path('admins/<int:pk>/', AdminRetrieveUpdateDestroy.as_view()),
    path('my_account/', UserRetrieve.as_view()),
]