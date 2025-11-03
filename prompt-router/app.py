"""
FastAPI Backend for Prompt Router System
Professional web interface with real-time routing
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Dict, Any, List
import json
import time
from datetime import datetime
import uvicorn

from extractor import extract_context
from router import PromptRouter
from main import PromptRoutingSystem

# Initialize FastAPI app
app = FastAPI(
    title="Prompt Router System",
    description="Advanced AI-powered prompt routing with intelligent agent selection",
    version="1.0.0"
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="web/static"), name="static")
templates = Jinja2Templates(directory="web/templates")

# Initialize routing system
routing_system = PromptRoutingSystem()

# Store routing history for analytics
routing_history = []

class PromptRequest(BaseModel):
    prompt: str
    user_id: str = "anonymous"

class RoutingResponse(BaseModel):
    success: bool
    user_prompt: str
    extracted_context: Dict[str, Any]
    routing_decision: Dict[str, Any]
    agent_response: Dict[str, Any]
    processing_time: float
    timestamp: str

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the main web interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/route", response_model=RoutingResponse)
async def route_prompt(prompt_request: PromptRequest):
    """
    Process a prompt through the advanced routing system with multi-agent collaboration and memory
    """
    print(f"\n🌐 DEBUG: API Route called")
    print(f"📝 DEBUG: Received prompt: '{prompt_request.prompt}'")
    print(f"👤 DEBUG: User ID: {prompt_request.user_id}")
    
    try:
        # Process the prompt with advanced features
        print("🔄 DEBUG: Starting prompt processing...")
        result = routing_system.process_prompt(prompt_request.prompt, prompt_request.user_id)
        print("✅ DEBUG: Prompt processing completed")
        
        # Create response
        response = RoutingResponse(
            success=result["success"],
            user_prompt=result["user_prompt"],
            extracted_context=result["extracted_context"],
            routing_decision=result["routing_decision"],
            agent_response=result["agent_response"],
            processing_time=result["processing_time"],
            timestamp=datetime.fromtimestamp(result["timestamp"]).isoformat()
        )
        
        # Store in history for analytics (enhanced with new features)
        routing_history.append({
            "user_id": prompt_request.user_id,
            "prompt": prompt_request.prompt,
            "agent": result["routing_decision"]["agent"],
            "confidence": result["routing_decision"]["confidence"],
            "processing_time": result["processing_time"],
            "timestamp": datetime.fromtimestamp(result["timestamp"]).isoformat(),
            "success": result["success"],
            "multi_agent_used": result["advanced_features"]["multi_agent_used"],
            "memory_enhanced": result["advanced_features"]["memory_enhanced"],
            "collaboration_type": result["advanced_features"]["collaboration_type"]
        })
        
        print(f"📤 DEBUG: Sending response - Success: {response.success}")
        return response
        
    except Exception as e:
        print(f"❌ DEBUG: API Error: {e}")
        print(f"❌ DEBUG: Error type: {type(e).__name__}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.get("/api/agents")
async def get_agents():
    """Get list of available agents"""
    agents = [
        {
            "name": "coding_agent",
            "display_name": "Coding Assistant",
            "description": "Helps with programming, debugging, and code development",
            "icon": "code",
            "color": "#3B82F6"
        },
        {
            "name": "marketing_agent",
            "display_name": "Marketing Strategist",
            "description": "Creates marketing campaigns and business strategies",
            "icon": "trending-up",
            "color": "#10B981"
        },
        {
            "name": "recipe_agent",
            "display_name": "Recipe Master",
            "description": "Provides cooking recipes and culinary guidance",
            "icon": "chef-hat",
            "color": "#F59E0B"
        },
        {
            "name": "rnd_agent",
            "display_name": "R&D Specialist",
            "description": "Assists with research and development projects",
            "icon": "flask",
            "color": "#8B5CF6"
        },
        {
            "name": "ux_agent",
            "display_name": "UX Designer",
            "description": "Creates user experience designs and interfaces",
            "icon": "palette",
            "color": "#EC4899"
        },
        {
            "name": "data_science_agent",
            "display_name": "Data Scientist",
            "description": "Analyzes data and provides insights",
            "icon": "bar-chart",
            "color": "#06B6D4"
        },
        {
            "name": "support_agent",
            "display_name": "Support Specialist",
            "description": "Provides customer support and troubleshooting",
            "icon": "help-circle",
            "color": "#84CC16"
        },
        {
            "name": "qa_agent",
            "display_name": "QA Engineer",
            "description": "Handles quality assurance and testing",
            "icon": "check-circle",
            "color": "#EF4444"
        },
        {
            "name": "devops_agent",
            "display_name": "DevOps Engineer",
            "description": "Manages deployment and infrastructure",
            "icon": "server",
            "color": "#6366F1"
        },
        {
            "name": "pm_agent",
            "display_name": "Project Manager",
            "description": "Handles project management and planning",
            "icon": "calendar",
            "color": "#F97316"
        }
    ]
    return {"agents": agents}

@app.get("/api/analytics")
async def get_analytics():
    """Get routing analytics and statistics"""
    if not routing_history:
        return {
            "total_requests": 0,
            "agent_distribution": {},
            "average_confidence": 0,
            "average_processing_time": 0,
            "success_rate": 0,
            "recent_activity": []
        }
    
    # Calculate statistics
    total_requests = len(routing_history)
    agent_counts = {}
    total_confidence = 0
    total_processing_time = 0
    successful_requests = 0
    
    for entry in routing_history:
        agent = entry["agent"]
        agent_counts[agent] = agent_counts.get(agent, 0) + 1
        total_confidence += entry["confidence"]
        total_processing_time += entry["processing_time"]
        if entry["success"]:
            successful_requests += 1
    
    # Recent activity (last 10)
    recent_activity = routing_history[-10:] if len(routing_history) > 10 else routing_history
    
    return {
        "total_requests": total_requests,
        "agent_distribution": agent_counts,
        "average_confidence": round(total_confidence / total_requests, 3),
        "average_processing_time": round(total_processing_time / total_requests, 3),
        "success_rate": round((successful_requests / total_requests) * 100, 1),
        "recent_activity": recent_activity
    }

@app.get("/api/conversation/summary")
async def get_conversation_summary():
    """Get conversation summary with memory insights"""
    try:
        summary = routing_system.get_conversation_summary()
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get conversation summary: {str(e)}")

@app.get("/api/conversation/export")
async def export_conversation_history():
    """Export conversation history"""
    try:
        history = routing_system.export_conversation_history()
        return {"history": history, "exported_at": datetime.now().isoformat()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export history: {str(e)}")

@app.get("/api/multi-agent/patterns")
async def get_multi_agent_patterns():
    """Get available multi-agent collaboration patterns"""
    try:
        patterns = routing_system.multi_agent_handler.multi_agent_patterns
        return {
            "patterns": patterns,
            "total_patterns": len(patterns),
            "description": "Available multi-agent collaboration patterns for complex queries"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get patterns: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint with advanced features status"""
    try:
        system_stats = routing_system.get_system_stats()
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "system": "Advanced Prompt Router v2.0.0",
            "features": {
                "multi_agent_collaboration": True,
                "conversation_memory": True,
                "intelligent_routing": True,
                "groq_integration": True
            },
            "stats": {
                "loaded_agents": system_stats["loaded_agents"],
                "total_interactions": system_stats.get("conversation_memory", {}).get("total_interactions", 0),
                "advanced_features_active": system_stats["advanced_features_active"]
            }
        }
    except Exception as e:
        return {
            "status": "degraded",
            "timestamp": datetime.now().isoformat(),
            "system": "Advanced Prompt Router v2.0.0",
            "error": str(e)
        }

if __name__ == "__main__":
    print("🚀 Starting Prompt Router System...")
    print("📡 Server will be available at: http://localhost:8000")
    print("📊 API Documentation: http://localhost:8000/docs")
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
