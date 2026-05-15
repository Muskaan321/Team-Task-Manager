from __future__ import annotations

import os
import sys
from datetime import timedelta
from pathlib import Path

import django
from django.utils import timezone


BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.users.models import User
from apps.workspace.models import Project, ProjectMember, Task


def seed() -> None:
    Task.objects.all().delete()
    ProjectMember.objects.all().delete()
    Project.objects.all().delete()
    User.objects.exclude(is_superuser=True).delete()

    admin = User.objects.create_user(
        full_name="System Admin",
        email="admin@example.com",
        password="Admin@12345",
        role=User.Role.ADMIN,
        is_staff=True,
    )
    members = [
        User.objects.create_user(full_name="User 1", email="user1@example.com", password="Member@12345"),
        User.objects.create_user(full_name="User 2", email="user2@example.com", password="Member@12345"),
        User.objects.create_user(full_name="User 3", email="user3@example.com", password="Member@12345"),
    ]

    website_project = Project.objects.create(
        name="Website Redesign",
        description="Refresh the marketing site with a cleaner onboarding flow.",
        status=Project.Status.ACTIVE,
        created_by=admin,
    )
    mobile_project = Project.objects.create(
        name="Mobile App Sprint",
        description="Deliver backlog items for the next mobile app release.",
        status=Project.Status.ACTIVE,
        created_by=admin,
    )

    ProjectMember.objects.bulk_create(
        [
            ProjectMember(project=website_project, user=admin),
            ProjectMember(project=website_project, user=members[0]),
            ProjectMember(project=website_project, user=members[1]),
            ProjectMember(project=mobile_project, user=admin),
            ProjectMember(project=mobile_project, user=members[1]),
            ProjectMember(project=mobile_project, user=members[2]),
        ],
        ignore_conflicts=True,
    )

    now = timezone.now()
    Task.objects.bulk_create(
        [
            Task(
                title="Create wireframes",
                description="Prepare revised homepage and pricing wireframes.",
                priority=Task.Priority.HIGH,
                status=Task.Status.IN_PROGRESS,
                due_date=now + timedelta(days=3),
                assigned_to=members[0],
                project=website_project,
                created_by=admin,
            ),
            Task(
                title="Write API integration tests",
                description="Cover auth refresh and project assignment flows.",
                priority=Task.Priority.MEDIUM,
                status=Task.Status.TODO,
                due_date=now + timedelta(days=5),
                assigned_to=members[1],
                project=mobile_project,
                created_by=admin,
            ),
            Task(
                title="Release checklist",
                description="Complete final regression pass before rollout.",
                priority=Task.Priority.HIGH,
                status=Task.Status.COMPLETED,
                due_date=now - timedelta(days=1),
                assigned_to=members[2],
                project=mobile_project,
                created_by=admin,
            ),
        ]
    )

    print(f"Seed complete. Users created: {User.objects.count()}")


if __name__ == "__main__":
    seed()
