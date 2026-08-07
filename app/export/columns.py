HEADERS = [
    "Sr. No.",
    "Planned Task for the Quarter",
    "Planned Activities for the Week",
    "Accomplishment",
    "Status",
    "Accomplishment Level",
    "Reason for Underperformance",
    "Way Forward",
    "Planned for Next Week",
    "Responsible",
]


def entry_to_row(index, entry):
    return [
        str(index),
        entry.planned_task_quarter or "",
        entry.planned_activities_week or "",
        entry.accomplishment or "",
        entry.status_label,
        entry.accomplishment_level_label,
        entry.reason_underperformance or "",
        entry.way_forward or "",
        entry.planned_next_week or "",
        entry.user.name if entry.user else "",
    ]
