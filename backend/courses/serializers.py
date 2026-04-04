from rest_framework import serializers
from django.db.models import Sum
from .models import Course, Section, Lesson, LessonProgress, Enrollment, ScheduledEvent


class LessonSerializer(serializers.ModelSerializer):
    type             = serializers.CharField(source='lesson_type')
    duration         = serializers.IntegerField(source='duration_minutes')
    bunnyLibraryId   = serializers.CharField(source='bunny_library_id')
    bunnyVideoId     = serializers.CharField(source='bunny_video_id')
    completed        = serializers.SerializerMethodField()

    class Meta:
        model  = Lesson
        fields = ['id', 'title', 'type', 'duration', 'completed',
                  'bunnyLibraryId', 'bunnyVideoId', 'is_preview', 'order']

    def get_completed(self, obj):
        user = self.context['request'].user
        return LessonProgress.objects.filter(user=user, lesson=obj).exists()


class SectionSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model  = Section
        fields = ['id', 'title', 'order', 'lessons']


class CourseListSerializer(serializers.ModelSerializer):
    title        = serializers.CharField(source='product.title')
    certificate  = serializers.BooleanField(source='has_certificate')
    progress     = serializers.SerializerMethodField()
    totalModules = serializers.SerializerMethodField()
    totalLessons = serializers.SerializerMethodField()
    totalMinutes = serializers.SerializerMethodField()

    class Meta:
        model  = Course
        fields = ['id', 'title', 'subtitle', 'instructor', 'modality', 'color',
                  'certificate', 'progress', 'totalModules', 'totalLessons', 'totalMinutes']

    def _all_lessons(self, obj):
        return Lesson.objects.filter(section__course=obj)

    def get_progress(self, obj):
        user   = self.context['request'].user
        total  = self._all_lessons(obj).count()
        if total == 0:
            return 0
        completed = LessonProgress.objects.filter(user=user, lesson__section__course=obj).count()
        return round(completed / total * 100)

    def get_totalModules(self, obj):
        return obj.sections.count()

    def get_totalLessons(self, obj):
        return self._all_lessons(obj).count()

    def get_totalMinutes(self, obj):
        result = self._all_lessons(obj).aggregate(total=Sum('duration_minutes'))['total']
        return result or 0


class CourseDetailSerializer(CourseListSerializer):
    sections = SectionSerializer(many=True, read_only=True)

    class Meta(CourseListSerializer.Meta):
        fields = CourseListSerializer.Meta.fields + ['sections']


class ScheduledEventSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ScheduledEvent
        fields = ['id', 'title', 'date', 'time', 'event_type', 'color', 'description']
        read_only_fields = ['color']
