import re
from typing import Optional, List, Dict, Any, Tuple
from app.schemas import IntentType, ConversationContext
from core.mock_data import employees_db, tickets_db, sales_data, company_policies


class IntentClassifier:
    def __init__(self):
        self.intent_patterns = {
            IntentType.EMPLOYEE_LOOKUP: [
                r"\b(who is|who are|find|look up|search|tell me about|info(?:rmation)?\s+(?:about|on))\b",
                r"\b(employee|staff|person|team member|colleague|coworker)\b",
                r"\b(department|team)\b.*\b(member|who|list)\b",
                r"\bwhere does|where is|location of|work(?:s|ing) (?:in|at)\b",
                r"\bemail|phone|contact\b.*\b(of|for)\b",
                r"\b(he|she|they)\b.*\b(work|role|department|email|phone)\b",
            ],
            IntentType.CREATE_TICKET: [
                r"\b(create|open|raise|submit|log|file|new)\b.*\b(ticket|issue|request|bug|incident)\b",
                r"\b(report|flag)\b.*\b(an? )?(issue|bug|problem|incident)\b",
                r"\bI need to\b.*\b(report|request|submit|create)\b",
                r"\b(file|submit|raise)\b.*\b(a )?(support|ticket|request)\b",
            ],
            IntentType.SALES_REPORT: [
                r"\b(sales|revenue|pipeline|deal|forecast)\s+(report|data|numbers|figures|summary)\b",
                r"\bquarterly\s+(report|summary|review|sales|revenue)\b",
                r"\bhow (?:are|did|is)\s+(we|sales|revenue|business)\s+(doing|performing|looking)\b",
                r"\b(sales|revenue)\s+(by|for|in|per|q[1-4])\b",
            ],
        }

    def classify(self, text: str) -> Tuple[IntentType, float]:
        text_lower = text.lower()
        best_intent = IntentType.UNKNOWN
        best_score = 0.0

        for intent, patterns in self.intent_patterns.items():
            score = 0.0
            for pattern in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    score += 1.0
            if score > best_score:
                best_score = score
                best_intent = intent

        if best_intent == IntentType.UNKNOWN:
            return IntentType.GENERAL, 0.5
        return best_intent, min(best_score / 2, 1.0)


class EntityExtractor:
    def extract_employee_name(self, text: str) -> Optional[str]:
        text_lower = text.lower()
        for emp_id, emp in employees_db.items():
            name_lower = emp["name"].lower()
            first_lower = emp["name"].split()[0].lower()
            last_lower = emp["name"].split()[-1].lower()
            if name_lower in text_lower or first_lower in text_lower or last_lower in text_lower:
                return emp_id
        return None

    def extract_department(self, text: str) -> Optional[str]:
        departments = ["engineering", "sales", "human resources", "hr", "finance", "marketing", "operations"]
        text_lower = text.lower()
        for dept in departments:
            if dept in text_lower:
                if dept == "hr":
                    return "Human Resources"
                return dept.title()
        return None

    def extract_ticket_title(self, text: str) -> Optional[str]:
        patterns = [
            r"(?:about|regarding|for|titled?|called?)\s+['\"]?(.+?)['\"]?\s*$",
            r"(?:create|open|submit)\s+(?:a\s+)?(?:ticket|issue|request)\s+(?:about|regarding|for)\s+(.+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip().strip("'\"")
        return None

    def extract_priority(self, text: str) -> str:
        text_lower = text.lower()
        if any(w in text_lower for w in ["critical", "urgent", "emergency", "asap", "immediately"]):
            return "critical"
        if any(w in text_lower for w in ["high", "important", "priority"]):
            return "high"
        if any(w in text_lower for w in ["low", "minor", "whenever"]):
            return "low"
        return "medium"

    def extract_quarter(self, text: str) -> str:
        match = re.search(r"q([1-4])\s*(?:20)?(\d{2})", text, re.IGNORECASE)
        if match:
            q = match.group(1)
            return f"Q{q}_2026"
        if "last quarter" in text.lower():
            return "Q1_2026"
        return "Q2_2026"


class BusinessActionHandler:
    def handle_employee_lookup(self, employee_id: Optional[str] = None,
                               department: Optional[str] = None) -> Dict[str, Any]:
        if employee_id and employee_id in employees_db:
            emp = employees_db[employee_id]
            return {"type": "employee_info", "data": emp}

        if department:
            dept_lower = department.lower()
            results = [
                emp for emp in employees_db.values()
                if emp["department"].lower() == dept_lower
            ]
            return {"type": "department_members", "department": department, "members": results, "count": len(results)}

        return {"type": "error", "message": "No matching employee found."}

    def handle_create_ticket(self, title: str, priority: str = "medium",
                             department: str = "General") -> Dict[str, Any]:
        new_id = f"TKT-{1000 + len(tickets_db) + 1}"
        ticket = {
            "id": new_id,
            "title": title,
            "status": "open",
            "priority": priority,
            "assignee": None,
            "created_at": "2026-06-24T10:00:00",
            "department": department
        }
        tickets_db.append(ticket)
        return {"type": "ticket_created", "ticket": ticket}

    def handle_sales_report(self, quarter: str = "Q2_2026") -> Dict[str, Any]:
        data = sales_data.get(quarter)
        if not data:
            return {"type": "error", "message": f"No sales data found for {quarter.replace('_', ' ')}."}
        return {"type": "sales_report", "data": data}

    def handle_general_query(self, text: str) -> str:
        text_lower = text.lower()
        policy_keywords = [
            "policy", "policies", "remote work", "vacation", "pto", "expense",
            "equipment", "security", "rules", "guidelines", "handbook"
        ]
        for keyword in policy_keywords:
            if keyword in text_lower:
                for topic, info in company_policies.items():
                    topic_words = topic.replace("_", " ").split()
                    if any(w in text_lower for w in topic_words):
                        return f"Company Policy - {topic.replace('_', ' ').title()}:\n{info}"
                for topic, info in company_policies.items():
                    if topic.replace("_", " ") in text_lower or topic.replace("_", "") in text_lower:
                        return f"Company Policy - {topic.replace('_', ' ').title()}:\n{info}"
        return ("I can help you with:\n"
                "- Employee lookups (e.g., 'Who is Sarah Chen?')\n"
                "- Creating support tickets (e.g., 'Create ticket about server issue')\n"
                "- Sales reports (e.g., 'Show Q2 sales report')\n"
                "- Company policies (e.g., 'What is the vacation policy?')")
