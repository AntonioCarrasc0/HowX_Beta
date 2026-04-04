from django.urls import path
from .views import (
    CourseListView, CourseDetailView, LessonCompleteView,
    CourseCreateView, ScheduleListCreateView, ScheduleDeleteView,
)

app_name = "courses"

urlpatterns = [
    path('',                                                   CourseListView.as_view(),         name='course-list'),
    path('create/',                                            CourseCreateView.as_view(),        name='course-create'),
    path('<int:pk>/',                                          CourseDetailView.as_view(),        name='course-detail'),
    path('<int:course_id>/lessons/<int:lesson_id>/complete/',  LessonCompleteView.as_view(),      name='lesson-complete'),
    path('schedule/',                                          ScheduleListCreateView.as_view(),  name='schedule-list'),
    path('schedule/<int:event_id>/',                           ScheduleDeleteView.as_view(),      name='schedule-delete'),
]
