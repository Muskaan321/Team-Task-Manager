from pydantic import BaseModel


class StatusCount(BaseModel):
    label: str
    value: int


class RecentActivityItem(BaseModel):
    type: str
    title: str
    subtitle: str
    timestamp: str


class DashboardSummary(BaseModel):
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    overdue_tasks: int
    assigned_to_me: int
    tasks_by_status: list[StatusCount]
    recent_activity: list[RecentActivityItem]
