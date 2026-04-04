from django.contrib import admin
from .models import Course, Section, Lesson, CourseResource, Enrollment, LessonProgress, ScheduledEvent


class SectionInline(admin.TabularInline):
    model  = Section
    extra  = 1
    fields = ('title', 'order', 'description')


class LessonInline(admin.TabularInline):
    model  = Lesson
    extra  = 1
    fields = ('title', 'order', 'lesson_type', 'duration_minutes',
              'bunny_library_id', 'bunny_video_id', 'is_preview', 'is_mandatory')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display  = ('__str__', 'instructor', 'modality', 'color', 'has_certificate', 'created_at')
    list_filter   = ('modality', 'has_certificate')
    search_fields = ('product__title', 'instructor')
    inlines       = [SectionInline]


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'order')
    inlines      = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display  = ('__str__', 'lesson_type', 'duration_minutes', 'is_preview', 'order')
    list_filter   = ('lesson_type', 'is_preview')
    search_fields = ('title',)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display  = ('user', 'course', 'enrolled_at')
    list_filter   = ('course',)
    search_fields = ('user__username',)


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display  = ('user', 'lesson', 'completed_at')
    list_filter   = ('lesson__section__course',)
    search_fields = ('user__username',)


@admin.register(ScheduledEvent)
class ScheduledEventAdmin(admin.ModelAdmin):
    list_display  = ('title', 'user', 'date', 'time', 'event_type', 'color')
    list_filter   = ('event_type', 'date')
    search_fields = ('title', 'user__username')
