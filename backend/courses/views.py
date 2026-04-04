from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.shortcuts import get_object_or_404

from .models import Course, Section, Lesson, LessonProgress, Enrollment, ScheduledEvent
from .serializers import CourseListSerializer, CourseDetailSerializer, ScheduledEventSerializer
from products.models import Product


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


class ScheduleListCreateView(APIView):
    """GET  /api/schedule/  — eventos del usuario autenticado
       POST /api/schedule/  — crea un nuevo evento"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        events = ScheduledEvent.objects.filter(user=request.user)
        return Response(ScheduledEventSerializer(events, many=True).data)

    def post(self, request):
        serializer = ScheduledEventSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ScheduleDeleteView(APIView):
    """DELETE /api/schedule/<id>/  — elimina un evento del usuario"""
    permission_classes = [IsAuthenticated]

    def delete(self, request, event_id):
        event = get_object_or_404(ScheduledEvent, id=event_id, user=request.user)
        event.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


def _user_can_create_courses(user):
    settings_obj = getattr(user, 'accountsettings', None)
    if user.is_staff or user.is_superuser:
        return True
    if settings_obj is None:
        return False
    roles = list(settings_obj.roles.values_list('name', flat=True))
    return any(r in roles for r in ['admin', 'teacher'])


class CourseCreateView(APIView):
    """POST /api/courses/create/  — crea curso completo (product + course + sections + lessons).
       Solo admin/teacher/staff."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not _user_can_create_courses(request.user):
            return Response({'error': 'Permiso denegado'}, status=status.HTTP_403_FORBIDDEN)

        data = request.data

        # 1. Product
        product = Product.objects.create(
            title=data.get('title', 'Sin título'),
            description=data.get('description', ''),
            type='course',
            price=data.get('price', 0),
        )

        # 2. Course
        course = Course.objects.create(
            product=product,
            subtitle=data.get('subtitle', ''),
            instructor=data.get('instructor', ''),
            color=data.get('color', '#4A6CF7'),
            modality=data.get('modality', 'online'),
            has_certificate=data.get('has_certificate', True),
        )

        # 3. Sections + Lessons
        for s_idx, section_data in enumerate(data.get('sections', [])):
            section = Section.objects.create(
                course=course,
                title=section_data.get('title', f'Módulo {s_idx + 1}'),
                order=s_idx,
            )
            for l_idx, lesson_data in enumerate(section_data.get('lessons', [])):
                Lesson.objects.create(
                    section=section,
                    title=lesson_data.get('title', f'Lección {l_idx + 1}'),
                    order=l_idx,
                    lesson_type=lesson_data.get('type', 'video'),
                    duration_minutes=lesson_data.get('duration', 0),
                    bunny_library_id=lesson_data.get('bunnyLibraryId', ''),
                    bunny_video_id=lesson_data.get('bunnyVideoId', ''),
                )

        return Response({'id': course.id, 'title': product.title}, status=status.HTTP_201_CREATED)
