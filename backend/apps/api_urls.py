from django.http import JsonResponse
from django.urls import path

from apps.users.views import LoginView, RefreshTokenView, RegisterView, UserListView, UserMeView
from apps.workspace.views import DashboardSummaryView, ProjectDetailView, ProjectListCreateView, TaskDetailView, TaskListCreateView


urlpatterns = [
    path("health", lambda request: JsonResponse({"status": "ok"})),
    path("auth/register", RegisterView.as_view()),
    path("auth/login", LoginView.as_view()),
    path("auth/refresh", RefreshTokenView.as_view()),
    path("users", UserListView.as_view()),
    path("users/me", UserMeView.as_view()),
    path("projects", ProjectListCreateView.as_view()),
    path("projects/<int:pk>", ProjectDetailView.as_view()),
    path("tasks", TaskListCreateView.as_view()),
    path("tasks/<int:pk>", TaskDetailView.as_view()),
    path("dashboard/summary", DashboardSummaryView.as_view()),
]
