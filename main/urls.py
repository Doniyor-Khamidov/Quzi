from django.urls import path
from .views import *

urlpatterns = [
    path('groups/', GroupList.as_view()),
    path('groups/<int:pk>/', GroupRetrieveUpdateDestroy.as_view()),
    path('quizzes/', QuizList.as_view()),
    path('quizzes/<int:pk>/', QuizRetrieveUpdateDestroy.as_view()),
    path('quizzes/create/', QuizCreate.as_view()),
    path('quizzes/<int:pk>/details/', QuizRetrieve.as_view()),
    path('quizzes/submission/', SubmissionCreate.as_view()),
]