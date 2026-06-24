from datetime import datetime, timedelta
from typing import Dict, List, Any


employees_db = {
    "EMP001": {
        "id": "EMP001",
        "name": "Sarah Chen",
        "department": "Engineering",
        "role": "Senior Software Engineer",
        "email": "sarah.chen@company.com",
        "phone": "+1-555-0101",
        "status": "active",
        "hire_date": "2021-03-15",
        "location": "San Francisco, CA"
    },
    "EMP002": {
        "id": "EMP002",
        "name": "Marcus Johnson",
        "department": "Sales",
        "role": "Sales Manager",
        "email": "marcus.j@company.com",
        "phone": "+1-555-0102",
        "status": "active",
        "hire_date": "2020-01-10",
        "location": "New York, NY"
    },
    "EMP003": {
        "id": "EMP003",
        "name": "Emily Rodriguez",
        "department": "Human Resources",
        "role": "HR Director",
        "email": "emily.r@company.com",
        "phone": "+1-555-0103",
        "status": "active",
        "hire_date": "2019-06-22",
        "location": "Chicago, IL"
    },
    "EMP004": {
        "id": "EMP004",
        "name": "David Kim",
        "department": "Engineering",
        "role": "DevOps Lead",
        "email": "david.kim@company.com",
        "phone": "+1-555-0104",
        "status": "on_leave",
        "hire_date": "2020-08-01",
        "location": "Seattle, WA"
    },
    "EMP005": {
        "id": "EMP005",
        "name": "Lisa Patel",
        "department": "Finance",
        "role": "Financial Analyst",
        "email": "lisa.patel@company.com",
        "phone": "+1-555-0105",
        "status": "active",
        "hire_date": "2022-02-14",
        "location": "Austin, TX"
    }
}

tickets_db: List[Dict[str, Any]] = [
    {
        "id": "TKT-1001",
        "title": "Server outage in production",
        "status": "resolved",
        "priority": "critical",
        "assignee": "EMP001",
        "created_at": "2026-06-20T09:00:00",
        "department": "Engineering"
    },
    {
        "id": "TKT-1002",
        "title": "New hire onboarding request",
        "status": "in_progress",
        "priority": "medium",
        "assignee": "EMP003",
        "created_at": "2026-06-22T14:30:00",
        "department": "Human Resources"
    },
    {
        "id": "TKT-1003",
        "title": "Q3 budget approval needed",
        "status": "open",
        "priority": "high",
        "assignee": "EMP005",
        "created_at": "2026-06-23T11:15:00",
        "department": "Finance"
    }
]

sales_data = {
    "Q2_2026": {
        "quarter": "Q2 2026",
        "total_revenue": 2450000,
        "deals_closed": 47,
        "pipeline_value": 1800000,
        "top_performer": "EMP002",
        "metrics": {
            "conversion_rate": 0.34,
            "avg_deal_size": 52128,
            "new_clients": 12,
            "recurring_revenue": 1890000
        }
    },
    "Q1_2026": {
        "quarter": "Q1 2026",
        "total_revenue": 2100000,
        "deals_closed": 38,
        "pipeline_value": 1650000,
        "top_performer": "EMP002",
        "metrics": {
            "conversion_rate": 0.31,
            "avg_deal_size": 55263,
            "new_clients": 9,
            "recurring_revenue": 1650000
        }
    }
}

company_policies = {
    "remote_work": "Employees may work remotely up to 3 days per week with manager approval.",
    "vacation": "Full-time employees receive 20 days PTO per year plus 10 holidays.",
    "expense_report": "Expenses under $500 can be approved by direct manager. Over $500 requires VP approval.",
    "equipment": "Laptop and monitor provided on hire. Additional equipment requests go through IT.",
    "security": "All employees must complete annual security training. Report incidents to security@company.com."
}
