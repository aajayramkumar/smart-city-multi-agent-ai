
import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.core.logging_config import setup_logging

from app.auth.routes import (
    router as staff_router,
    citizen_router
)

from app.admin.routes import router as admin_router
from app.agents.graph import smart_city_graph
from app.tools.dashboard_tool import get_dashboard_statistics


# ==========================================
# CENTRALIZED LOGGING CONFIGURATION
# ==========================================

setup_logging()

logger = logging.getLogger("smart_city.api")


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Smart City AI Assistant",
    description="Multi-Agent AI Assistant for Smart City Services",
    version="1.0.0"
)

app.include_router(staff_router)
app.include_router(citizen_router)
app.include_router(admin_router)


# ==========================================
# PYDANTIC REQUEST MODEL
# ==========================================

class ChatRequest(BaseModel):

    user_message: str = Field(
        ...,
        min_length=1,
        max_length=2000
    )

    thread_id: str = Field(
        default="default-user",
        min_length=1,
        max_length=100
    )


# ==========================================
# HOME API
# ==========================================

@app.get("/")
def home():

    return {
        "success": True,
        "message": "Welcome to Smart City AI Assistant!"
    }


# ==========================================
# HEALTH API
# ==========================================

@app.get("/health")
def health_check():

    return {
        "success": True,
        "message": "API is running"
    }


# ==========================================
# CHAT API
# ==========================================

@app.post("/chat")
def chat(request: ChatRequest):

    try:

        logger.info("Chat request received")

        config = {
            "configurable": {
                "thread_id": request.thread_id
            }
        }

        result = smart_city_graph.invoke(
            {
                "user_message": request.user_message
            },
            config=config
        )

        logger.info("Chat request processed successfully")

        return {
            "success": True,
            "response": result.get("response", "")
        }

    except Exception:

        logger.exception(
            "Error while processing chat request"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process your message."
        )


# ==========================================
# DASHBOARD STATISTICS API
# ==========================================

@app.get("/dashboard/stats")
def dashboard_stats():

    try:

        logger.info(
            "Dashboard statistics requested"
        )

        result = get_dashboard_statistics()

        logger.info(
            "Dashboard statistics retrieved successfully"
        )

        return result

    except Exception:

        logger.exception(
            "Error retrieving dashboard statistics"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve dashboard statistics."
        )
