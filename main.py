from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from pydantic import ValidationError as PydanticValidationError
import uvicorn
import time

from app.schemas import QuestionRequest, AssistantResponse, ActionResponse, IntentType
from core.ai_engine import IntentClassifier, EntityExtractor, BusinessActionHandler
from core.memory import memory
from core.monitoring import audit, metrics


intent_classifier = IntentClassifier()
entity_extractor = EntityExtractor()
action_handler = BusinessActionHandler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    audit.log("service_started", {"version": "1.0.0"})
    yield
    audit.log("service_stopped", {})


app = FastAPI(
    title="Enterprise AI Assistant",
    description="AI-powered assistant for business operations",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(PydanticValidationError)
async def validation_exception_handler(request: Request, exc: PydanticValidationError):
    errors = []
    for error in exc.errors():
        loc = " -> ".join(str(l) for l in error["loc"])
        errors.append({"field": loc, "message": error["msg"]})
    audit.log("validation_error", {"errors": errors})
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation failed",
            "details": errors,
            "hint": "Check that 'question' is a non-empty string (1-1000 chars)"
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    audit.log("http_error", {"status": exc.status_code, "detail": exc.detail})
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status_code": exc.status_code}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    audit.log("unhandled_error", {"error": str(exc)})
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "enterprise-assistant",
        "active_conversations": memory.get_active_count(),
    }


@app.get("/metrics")
async def get_metrics():
    return metrics.get_metrics()


@app.get("/audit")
async def get_audit_log(n: int = 50):
    return {"events": audit.get_recent(n)}


@app.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    deleted = memory.delete(conversation_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")
    audit.log("conversation_deleted", {"conversation_id": conversation_id})
    return {"deleted": True, "conversation_id": conversation_id}


@app.post("/ask", response_model=AssistantResponse)
async def ask_assistant(request: QuestionRequest):
    start_time = time.time()

    question = request.question.strip()
    if not question:
        audit.log("empty_question", {"conversation_id": request.conversation_id})
        raise HTTPException(status_code=400, detail="Question cannot be empty. Please provide a question.")

    context = memory.get_or_create(request.conversation_id)
    conversation_id = context.conversation_id
    memory.add_message(conversation_id, "user", question)

    audit.log("question_received", {
        "question": question[:100],
        "conversation_id": conversation_id,
    })

    intent, confidence = intent_classifier.classify(question)

    response_answer = ""
    action_result = None
    action_type = None

    try:
        if intent == IntentType.EMPLOYEE_LOOKUP:
            employee_id = entity_extractor.extract_employee_name(question)
            department = entity_extractor.extract_department(question)

            if employee_id:
                memory.set_entity(conversation_id, "last_employee", employee_id)
            elif memory.has_context_for(conversation_id, "last_employee") and (
                "he" in question.lower() or "she" in question.lower() or "they" in question.lower()
            ):
                employee_id = memory.get_entity(conversation_id, "last_employee")

            result = action_handler.handle_employee_lookup(employee_id, department)

            if result["type"] == "employee_info":
                emp = result["data"]
                response_answer = (
                    f"Here's the information for {emp['name']}:\n"
                    f"- Department: {emp['department']}\n"
                    f"- Role: {emp['role']}\n"
                    f"- Email: {emp['email']}\n"
                    f"- Phone: {emp['phone']}\n"
                    f"- Location: {emp['location']}\n"
                    f"- Status: {emp['status']}"
                )
                action_result = ActionResponse(action_taken="employee_lookup", details=result)
                action_type = "employee_lookup"
            elif result["type"] == "department_members":
                members = result["members"]
                names = ", ".join([m["name"] for m in members])
                response_answer = f"The {result['department']} department has {result['count']} members: {names}"
                action_result = ActionResponse(action_taken="department_lookup", details=result)
                action_type = "department_lookup"
            else:
                response_answer = (
                    "I couldn't find an employee matching your query.\n"
                    "Please try:\n"
                    "- A full name (e.g., 'Sarah Chen')\n"
                    "- A department (e.g., 'Engineering')\n"
                    "- Available employees: Sarah Chen, Marcus Johnson, Emily Rodriguez, David Kim, Lisa Patel"
                )

        elif intent == IntentType.CREATE_TICKET:
            title = entity_extractor.extract_ticket_title(question)
            priority = entity_extractor.extract_priority(question)
            department = entity_extractor.extract_department(question) or "General"

            if not title:
                if memory.has_context_for(conversation_id, "pending_ticket"):
                    title = memory.get_entity(conversation_id, "pending_ticket")
                else:
                    title = question[:100]

            result = action_handler.handle_create_ticket(title, priority, department)
            ticket = result["ticket"]
            response_answer = (
                f"Ticket created successfully!\n"
                f"- Ticket ID: {ticket['id']}\n"
                f"- Title: {ticket['title']}\n"
                f"- Priority: {ticket['priority']}\n"
                f"- Status: {ticket['status']}\n"
                f"- Department: {ticket['department']}"
            )
            action_result = ActionResponse(action_taken="create_ticket", details=result)
            action_type = "create_ticket"

        elif intent == IntentType.SALES_REPORT:
            quarter = entity_extractor.extract_quarter(question)
            result = action_handler.handle_sales_report(quarter)

            if result["type"] == "sales_report":
                data = result["data"]
                m = data["metrics"]
                response_answer = (
                    f"Sales Report for {data['quarter']}:\n"
                    f"- Total Revenue: ${data['total_revenue']:,}\n"
                    f"- Deals Closed: {data['deals_closed']}\n"
                    f"- Pipeline Value: ${data['pipeline_value']:,}\n"
                    f"- Conversion Rate: {m['conversion_rate']:.0%}\n"
                    f"- Average Deal Size: ${m['avg_deal_size']:,}\n"
                    f"- New Clients: {m['new_clients']}"
                )
                action_result = ActionResponse(action_taken="sales_report", details=result)
                action_type = "sales_report"
            else:
                response_answer = result["message"]

        else:
            response_answer = action_handler.handle_general_query(question)

    except Exception as e:
        metrics.record_request(intent.value, None, (time.time() - start_time) * 1000, error=True)
        audit.log("processing_error", {"error": str(e), "conversation_id": conversation_id})
        response_answer = "An error occurred while processing your request. Please try again."
        raise HTTPException(status_code=500, detail=response_answer)

    memory.add_message(conversation_id, "assistant", response_answer)
    response_time_ms = (time.time() - start_time) * 1000
    metrics.record_request(intent.value, action_type, response_time_ms)
    metrics.record_conversation()

    audit.log("question_processed", {
        "intent": intent.value,
        "action": action_type,
        "response_time_ms": round(response_time_ms, 2),
        "conversation_id": conversation_id,
    })

    return AssistantResponse(
        answer=response_answer,
        action=action_result,
        conversation_id=conversation_id
    )


def run():
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    run()
