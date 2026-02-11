from django.template.context_processors import request
from drf_yasg.openapi import Response
from drf_yasg.utils import swagger_auto_schema
from rest_framework import permissions
from rest_framework.exceptions import PermissionDenied

from .serializers import *
from rest_framework.views import APIView

from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, CreateAPIView, RetrieveAPIView
from users.permission import *

class GroupList(ListCreateAPIView):

    queryset = Group.objects.all()
    serializer_class = GroupSerializer

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return (IsAdminOrTeacher(),)
        return (IsAdmin(),)

    def get_queryset(self):
        user = self.request.user
        if user.role == 'Teacher':
            return user.groups.all()
        return self.queryset.all()


class GroupRetrieveUpdateDestroy(RetrieveUpdateDestroyAPIView):

    queryset = Group.objects.all()
    serializer_class = GroupSerializer

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return (IsAdminOrTeacher(),)
        return (IsAdmin(),)

    def get_queryset(self):
        user = self.request.user
        if user.role == 'Teacher':
            return user.groups.all()
        return self.queryset.all()

class QuizList(ListCreateAPIView):
    queryset = Quiz.objects.all()

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return self.queryset.none()

        if user.role == 'Admin':
            return self.queryset.all()
        elif user.role == 'Teacher':
            return self.queryset.filter(teacher=user)
        else:
            student_groups = user.groups.all()
            return self.queryset.filter(groups__in=student_groups).distinct()

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return (IsAuthenticated(),)
        return (IsAdminOrTeacher(),)

    def get_serializer_class(self):
        if self.request.method in permissions.SAFE_METHODS:
            return QuizSafeSerializer
        return QuizSerializer

    def perform_create(self, serializer):
        user = self.request.user

        if user.role == 'Teacher':
            teacher_groups = user.groups.all()
            serializer_groups = [obj.id for obj in serializer.validated_data['groups']]

            allowed_groups = teacher_groups.filter(id__in=serializer_groups)

            quiz = serializer.save(teacher=user)
            quiz.groups.set(allowed_groups.values_list('id', flat=True))

        elif user.role == 'Admin':
            serializer.save()
        else:
            raise PermissionDenied(detail='Only Teacher or Admin can create quiz')

class QuizRetrieveUpdateDestroy(RetrieveUpdateDestroyAPIView):
    queryset = Quiz.objects.all()

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return (IsAuthenticated(),)
        return (IsAdminOrTeacher(),)

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return self.queryset.none()
        elif user.role == 'Admin':
            return self.queryset.all()
        elif user.role == 'Teacher':
            return self.queryset.filter(teacher=user)
        else:
            student_groups = user.groups.all()
            return self.queryset.filter(groups__in=student_groups).distinct()

    def get_serializer_class(self):
        if self.request.method in permissions.SAFE_METHODS:
            return QuizSafeSerializer
        return QuizSerializer

    def perform_update(self, serializer):
        user = self.request.user
        instance = serializer.instance

        if user.role == 'Teacher':

            if instance.teacher != user:
                raise PermissionDenied(detail='Only Teacher can update own quiz')
            else:
                teacher_groups = user.groups.all()
                serializer_groups = [obj.id for obj in serializer.validated_data['groups']]

                allowed_groups = teacher_groups.filter(id__in=serializer_groups)

                quiz = serializer.save(teacher=user)
                quiz.groups.set(allowed_groups.values_list('id', flat=True))

                serializer.save(teacher=user)
        else:
            serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user

        if user.role == 'Teacher':
            if instance.teacher == user:
                instance.delete()
            else:
                raise PermissionDenied(detail='Only Teacher can delete own quiz')

        else:
            instance.delete()

class QuizCreate(CreateAPIView):
    permission_classes = [IsAdminOrTeacher]

    queryset = Quiz.objects.all()
    serializer_class = QuizCreateSerializer


class QuizRetrieve(RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    queryset = Quiz.objects.all()
    serializer_class = QuizGetSerializer

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return self.queryset.none()

        if user.role == 'Admin':
            return self.queryset.all()
        elif user.role == 'Teacher':
            return self.queryset.filter(teacher=user)
        else:
            student_groups = user.groups.all()
            return self.queryset.filter(groups__in=student_groups).distinct()

class SubmissionCreate(APIView):
    permission_classes = [IsStudent]

    @swagger_auto_schema(
        request_body=SubmissionCreateSerializer,
    )

    def post(self):
        serializer = SubmissionCreateSerializer(
            data=request.data,
            context={'request': request}
        )

        serializer.is_valid(raise_exception=True)


        quiz_groups = get_object_or_404(Quiz, pk=serializer.validated_data['quiz']).groups.all().values_list('id', flat=True)
        user_groups = self.request.user.groups.all().values_list('id', flat=True)

        if not set(quiz_groups).intersection(set(user_groups)):
            raise PermissionDenied(detail='You cannot submit quiz')

        result = serializer.save()
        return Response(result)




