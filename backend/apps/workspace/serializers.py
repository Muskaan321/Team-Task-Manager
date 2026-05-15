from __future__ import annotations

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from apps.users.models import User
from apps.users.serializers import UserSummarySerializer
from apps.workspace.models import Project, ProjectMember, Task


class ProjectSerializer(serializers.ModelSerializer):
    created_by = UserSummarySerializer(read_only=True)
    members = serializers.SerializerMethodField()
    task_count = serializers.SerializerMethodField()
    member_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)

    class Meta:
        model = Project
        fields = (
            "id",
            "name",
            "description",
            "status",
            "created_at",
            "updated_at",
            "created_by",
            "members",
            "task_count",
            "member_ids",
        )

    def get_members(self, obj):
        members = [membership.user for membership in obj.project_members.select_related("user").all()]
        return UserSummarySerializer(members, many=True).data

    def get_task_count(self, obj):
        return getattr(obj, "task_count", obj.tasks.count())

    def validate_member_ids(self, value):
        users = User.objects.filter(id__in=value)
        if users.count() != len(set(value)):
            raise serializers.ValidationError("One or more selected members do not exist.")
        return list(set(value))

    @transaction.atomic
    def create(self, validated_data):
        member_ids = validated_data.pop("member_ids", [])
        request_user = self.context["request"].user
        project = Project.objects.create(created_by=request_user, **validated_data)
        memberships = set(member_ids)
        memberships.add(request_user.id)
        ProjectMember.objects.bulk_create(
            [ProjectMember(project=project, user_id=user_id) for user_id in memberships],
            ignore_conflicts=True,
        )
        return project

    @transaction.atomic
    def update(self, instance, validated_data):
        member_ids = validated_data.pop("member_ids", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if member_ids is not None:
            desired_ids = set(member_ids)
            desired_ids.add(instance.created_by_id)
            ProjectMember.objects.filter(project=instance).exclude(user_id__in=desired_ids).delete()
            existing_ids = set(instance.project_members.values_list("user_id", flat=True))
            ProjectMember.objects.bulk_create(
                [ProjectMember(project=instance, user_id=user_id) for user_id in desired_ids if user_id not in existing_ids],
                ignore_conflicts=True,
            )

        return instance


class TaskSerializer(serializers.ModelSerializer):
    assigned_to_id = serializers.PrimaryKeyRelatedField(
        source="assigned_to",
        queryset=User.objects.all(),
        allow_null=True,
        required=False,
    )
    project_id = serializers.PrimaryKeyRelatedField(source="project", queryset=Project.objects.all())
    assigned_to = UserSummarySerializer(read_only=True)
    created_by = UserSummarySerializer(read_only=True)
    project_name = serializers.CharField(source="project.name", read_only=True)

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "priority",
            "status",
            "due_date",
            "assigned_to_id",
            "assigned_to",
            "created_by",
            "project_id",
            "project_name",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs):
        project = attrs.get("project", getattr(self.instance, "project", None))
        assigned_to = attrs.get("assigned_to", getattr(self.instance, "assigned_to", None))
        due_date = attrs.get("due_date", getattr(self.instance, "due_date", None))
        status = attrs.get("status", getattr(self.instance, "status", Task.Status.TODO))

        if assigned_to:
            membership_exists = ProjectMember.objects.filter(project=project, user=assigned_to).exists()
            if not membership_exists:
                raise serializers.ValidationError({"assigned_to_id": ["Assigned user must belong to the selected project."]})

        if due_date and due_date < timezone.now() and status not in {Task.Status.COMPLETED, Task.Status.OVERDUE}:
            raise serializers.ValidationError({"due_date": ["Due date must not be in the past unless the task is completed or overdue."]})

        return attrs

    def create(self, validated_data):
        return Task.objects.create(created_by=self.context["request"].user, **validated_data)


class MemberTaskStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ("status",)


class DashboardSummarySerializer(serializers.Serializer):
    total_tasks = serializers.IntegerField()
    completed_tasks = serializers.IntegerField()
    pending_tasks = serializers.IntegerField()
    overdue_tasks = serializers.IntegerField()
    assigned_to_me = serializers.IntegerField()
    tasks_by_status = serializers.ListField()
    recent_activity = serializers.ListField()
