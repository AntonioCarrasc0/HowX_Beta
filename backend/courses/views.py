from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Course, Lesson, LessonProgress, Enrollment
from .serializers import CourseListSerializer, CourseDetailSerializer


class CourseListView(generics.ListAPIView):
    """GET /api/courses/  — cursos en los que el usuario está matriculado."""
    serializer_class   = CourseListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Course.objects.filter(
            enrollments__user=self.request.user
        ).select_related('product').prefetch_related('sections__lessons')


class CourseDetailView(generics.RetrieveAPIView):
    """GET /api/courses/<id>/  — detalle completo con secciones y lecciones."""
    serializer_class   = CourseDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Course.objects.filter(
            enrollments__user=self.request.user
        ).select_related('product').prefetch_related('sections__lessons')


class LessonCompleteView(APIView):
    """POST   /api/courses/<course_id>/lessons/<lesson_id>/complete/  → marca completada
       DELETE /api/courses/<course_id>/lessons/<lesson_id>/complete/  → desmarca"""
    permission_classes = [IsAuthenticated]

    def post(self, request, course_id, lesson_id):
        lesson = get_object_or_404(
            Lesson, id=lesson_id, section__course_id=course_id,
            section__course__enrollments__user=request.user
        )
        LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
        return Response({'status': 'completed'})

    def delete(self, request, course_id, lesson_id):
        LessonProgress.objects.filter(
            user=request.user, lesson_id=lesson_id,
            lesson__section__course_id=course_id
        ).delete()
        return Response({'status': 'uncompleted'})
