from django.urls import path
from .views import CourseListView, CourseDetailView, LessonCompleteView

app_name = "courses"

urlpatterns = [
    path('',                                              CourseListView.as_view(),    name='course-list'),
    path('<int:pk>/',                                     CourseDetailView.as_view(),  name='course-detail'),
    path('<int:course_id>/lessons/<int:lesson_id>/complete/', LessonCompleteView.as_view(), name='lesson-complete'),
]
