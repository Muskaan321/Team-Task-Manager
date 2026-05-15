from __future__ import annotations

from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.views import APIView

from apps.common.api import success_response
from apps.common.pagination import StandardPagination
from apps.common.permissions import IsAdminRole
from apps.workspace.models import Project, ProjectMember, Task
from apps.workspace.serializers import (
    DashboardSummarySerializer,
    MemberTaskStatusSerializer,
    ProjectSerializer,
    TaskSerializer,
)


class ProjectListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        queryset = Project.objects.select_related("created_by").prefetch_related("project_members__user", "tasks").annotate(
            task_count=Count("tasks", distinct=True)
        )
        user = self.request.user
        if user.role != "admin":
            queryset = queryset.filter(project_members__user=user)

        search = self.request.query_params.get("search")
        status_filter = self.request.query_params.get("status")
        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(description__icontains=search))
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        return queryset.distinct()

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return success_response("Projects retrieved successfully.", serializer.data, self.paginator.get_meta())

    def create(self, request, *args, **kwargs):
        if request.user.role != "admin":
            raise PermissionDenied("Admin access required.")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        project = serializer.save()
        read_serializer = self.get_serializer(project)
        return success_response("Project created successfully.", read_serializer.data, status_code=status.HTTP_201_CREATED)


class ProjectDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectSerializer
    queryset = Project.objects.select_related("created_by").prefetch_related("project_members__user", "tasks").annotate(
        task_count=Count("tasks", distinct=True)
    )

    def get_object(self):
        project = get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])
        if self.request.user.role != "admin" and not ProjectMember.objects.filter(project=project, user=self.request.user).exists():
            raise PermissionDenied("You do not have access to this project.")
        return project

    def retrieve(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object())
        return success_response("Project retrieved successfully.", serializer.data)

    def update(self, request, *args, **kwargs):
        if request.user.role != "admin":
            raise PermissionDenied("Admin access required.")
        partial = request.method.lower() == "patch"
        serializer = self.get_serializer(self.get_object(), data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        project = serializer.save()
        return success_response("Project updated successfully.", self.get_serializer(project).data)

    def destroy(self, request, *args, **kwargs):
        if request.user.role != "admin":
            raise PermissionDenied("Admin access required.")
        self.get_object().delete()
        return success_response("Project deleted successfully.")


class TaskListCreateView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        queryset = Task.objects.select_related("assigned_to", "created_by", "project")
        user = self.request.user
        if user.role != "admin":
            queryset = queryset.filter(assigned_to=user)

        search = self.request.query_params.get("search")
        status_filter = self.request.query_params.get("status")
        priority = self.request.query_params.get("priority")
        project_id = self.request.query_params.get("project_id")
        if search:
            queryset = queryset.filter(Q(title__icontains=search) | Q(description__icontains=search))
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if priority:
            queryset = queryset.filter(priority=priority)
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return success_response("Tasks retrieved successfully.", serializer.data, self.paginator.get_meta())

    def create(self, request, *args, **kwargs):
        if request.user.role != "admin":
            raise PermissionDenied("Admin access required.")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        task = serializer.save()
        return success_response("Task created successfully.", self.get_serializer(task).data, status_code=status.HTTP_201_CREATED)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TaskSerializer
    queryset = Task.objects.select_related("assigned_to", "created_by", "project")

    def get_object(self):
        task = get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])
        user = self.request.user
        if user.role != "admin" and task.assigned_to_id != user.id:
            raise PermissionDenied("Members can only access their own assigned tasks.")
        return task

    def retrieve(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object())
        return success_response("Task retrieved successfully.", serializer.data)

    def update(self, request, *args, **kwargs):
        task = self.get_object()
        partial = request.method.lower() == "patch"
        if request.user.role == "admin":
            serializer = self.get_serializer(task, data=request.data, partial=partial)
        else:
            serializer = MemberTaskStatusSerializer(task, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        task.refresh_from_db()
        return success_response("Task updated successfully.", self.get_serializer(task).data)

    def destroy(self, request, *args, **kwargs):
        if request.user.role != "admin":
            raise PermissionDenied("Admin access required.")
        self.get_object().delete()
        return success_response("Task deleted successfully.")


class DashboardSummaryView(APIView):
    def get(self, request):
        tasks = Task.objects.select_related("project").all()
        if request.user.role != "admin":
            tasks = tasks.filter(assigned_to=request.user)

        now = timezone.now()
        total_tasks = tasks.count()
        completed_tasks = tasks.filter(status=Task.Status.COMPLETED).count()
        overdue_tasks = tasks.filter(due_date__lt=now).exclude(status=Task.Status.COMPLETED).count()
        pending_tasks = total_tasks - completed_tasks
        assigned_to_me = tasks.filter(assigned_to=request.user).count()

        grouped = tasks.values("status").annotate(value=Count("id")).order_by("status")
        recent_tasks = tasks.order_by("-updated_at")[:5]

        summary = {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "overdue_tasks": overdue_tasks,
            "assigned_to_me": assigned_to_me,
            "tasks_by_status": [{"label": item["status"], "value": item["value"]} for item in grouped],
            "recent_activity": [
                {
                    "type": "task",
                    "title": task.title,
                    "subtitle": f"Status changed to {task.get_status_display()}",
                    "timestamp": task.updated_at.isoformat(),
                }
                for task in recent_tasks
            ],
        }
        serializer = DashboardSummarySerializer(summary)
        return success_response("Dashboard summary retrieved successfully.", serializer.data)
