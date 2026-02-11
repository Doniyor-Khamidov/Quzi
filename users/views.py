from django.shortcuts import render
from rest_framework import permissions
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, RetrieveAPIView
from .permission import *
from .serializers import *

class UserRetrieve(RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    queryset = User.objects.filter()
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

class AdminList(ListCreateAPIView):
    permission_classes = [IsAdmin]

    queryset = User.objects.filter(role="Admin")
    serializer_class = AdminSerializer

class AdminRetrieveUpdateDestroy(RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdmin]

    queryset = User.objects.filter(role="Admin")
    serializer_class = AdminSerializer


class TeacherList(ListCreateAPIView):
    permission_classes = [IsAdmin]

    queryset = User.objects.filter(role="Teacher")
    serializer_class = TeacherSerializer

class TeacherRetrieveUpdateDestroy(RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdmin]

    queryset = User.objects.filter(role="Teacher")
    serializer_class = TeacherSerializer

class StudentList(ListCreateAPIView):
    permission_classes = [IsAdmin]
    queryset = User.objects.filter(role="Student")
    serializer_class = StudentSerializer

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return (IsAdminOrTeacher(),)
        return (IsAdmin(),)

class StudentRetrieveUpdateDestroy(RetrieveUpdateDestroyAPIView):
    queryset = User.objects.filter(role="Student")
    serializer_class = StudentSerializer

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return (IsAdminOrTeacher(),)
        return (IsAdmin(),)