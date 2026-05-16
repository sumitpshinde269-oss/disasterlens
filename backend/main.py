import asyncio
import json
from datetime import datetime
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database import engine, SessionLocal, get_db, init_db
from backend.models import Post, Alert, Notification
from backend.simulator import Simulator
from backend.nlp_engine import analyze_post

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except Exception:
                pass

manager = ConnectionManager()

@app.on_event("startup")
async def startup_event():
    init_db()
    asyncio.create_task(run_simulator())

async def run_simulator():
    simulator = Simulator()
    while True:
        db = SessionLocal()
        try:
            raw_post = simulator.generate_post_data()
            analysis = analyze_post(raw_post["text"], raw_post["location"])
            
            new_post = Post(
                username=raw_post["username"],
                platform=raw_post["platform"],
                text=raw_post["text"],
                location=raw_post["location"],
                is_disaster=analysis["is_disaster"],
                disaster_type=analysis["disaster_type"],
                severity=analysis["severity"],
                confidence=analysis["confidence"],
                summary=analysis["summary"],
                keywords=",".join(analysis["keywords"]) if analysis["keywords"] else ""
            )
            db.add(new_post)
            db.commit()
            db.refresh(new_post)
            
            new_alert = None
            new_notif = None
            if analysis["is_disaster"]:
                new_alert = Alert(
                    post_id=new_post.id,
                    disaster_type=analysis["disaster_type"],
                    severity=analysis["severity"],
                    location=raw_post["location"]
                )
                db.add(new_alert)
                db.commit()
                db.refresh(new_alert)

                new_notif = Notification(alert_id=new_alert.id)
                db.add(new_notif)
                db.commit()
                db.refresh(new_notif)
            
            msg = {
                "type": "new_post",
                "post": {
                    "id": new_post.id,
                    "username": new_post.username,
                    "platform": new_post.platform,
                    "text": new_post.text,
                    "location": new_post.location,
                    "coords": raw_post["coords"],
                    "timestamp": new_post.timestamp.isoformat(),
                    "is_disaster": new_post.is_disaster,
                    "disaster_type": new_post.disaster_type,
                    "severity": new_post.severity,
                    "confidence": new_post.confidence,
                    "summary": new_post.summary,
                    "keywords": new_post.keywords.split(",") if new_post.keywords else []
                }
            }
            if new_alert and new_notif:
                msg["alert"] = {
                    "id": new_alert.id,
                    "post_id": new_alert.post_id,
                    "disaster_type": new_alert.disaster_type,
                    "severity": new_alert.severity,
                    "location": new_alert.location,
                    "timestamp": new_alert.timestamp.isoformat(),
                    "acknowledged": new_alert.acknowledged,
                    "status": new_alert.status,
                    "officer_note": new_alert.officer_note,
                    "coords": raw_post["coords"],
                    "post_text": new_post.text,
                    "citizen_name": new_post.username,
                    "summary": new_post.summary,
                    "confidence": new_post.confidence
                }
                msg["notification"] = {
                    "id": new_notif.id,
                    "alert_id": new_alert.id,
                    "is_read": new_notif.is_read,
                    "timestamp": new_notif.timestamp.isoformat(),
                    "severity": new_alert.severity,
                    "disaster_type": new_alert.disaster_type,
                    "location": new_alert.location,
                    "citizen_name": new_post.username
                }
            
            await manager.broadcast(msg)
        except Exception as e:
            print(f"Simulator error: {e}")
        finally:
            db.close()
        await asyncio.sleep(5)

@app.get("/api/alerts")
def get_alerts(db: Session = Depends(get_db)):
    alerts = db.query(Alert).order_by(Alert.timestamp.desc()).limit(100).all()
    simulator = Simulator()
    result = []
    for a in alerts:
        post = db.query(Post).filter(Post.id == a.post_id).first()
        result.append({
            "id": a.id, "post_id": a.post_id, "disaster_type": a.disaster_type,
            "severity": a.severity, "location": a.location, 
            "timestamp": a.timestamp.isoformat(), "acknowledged": a.acknowledged,
            "status": a.status, "officer_note": a.officer_note,
            "coords": simulator.location_coords.get(a.location, [20.5937, 78.9629]),
            "post_text": post.text if post else "No text",
            "citizen_name": post.username if post else "Unknown",
            "summary": post.summary if post else "",
            "confidence": post.confidence if post else 0.0
        })
    return result

@app.get("/api/notifications")
def get_notifications(db: Session = Depends(get_db)):
    notifs = db.query(Notification, Alert, Post).join(Alert, Notification.alert_id == Alert.id).join(Post, Alert.post_id == Post.id).order_by(Notification.timestamp.desc()).limit(100).all()
    result = []
    for n, a, p in notifs:
        result.append({
            "id": n.id,
            "alert_id": a.id,
            "is_read": n.is_read,
            "timestamp": n.timestamp.isoformat(),
            "severity": a.severity,
            "disaster_type": a.disaster_type,
            "location": a.location,
            "citizen_name": p.username
        })
    return result

@app.put("/api/notifications/{n_id}/read")
def read_notification(n_id: int, db: Session = Depends(get_db)):
    n = db.query(Notification).filter(Notification.id == n_id).first()
    if n:
        n.is_read = True
        db.commit()
    return {"status": "success"}

@app.put("/api/notifications/read_all")
def read_all_notifications(db: Session = Depends(get_db)):
    db.query(Notification).filter(Notification.is_read == False).update({"is_read": True})
    db.commit()
    return {"status": "success"}

@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db)):
    total_posts = db.query(Post).count()
    total_disasters = db.query(Post).filter(Post.is_disaster == True).count()
    active_alerts = db.query(Alert).filter(Alert.status != "resolved").count()
    acknowledged_alerts = db.query(Alert).filter(Alert.status == "acknowledged").count()
    resolved_alerts = db.query(Alert).filter(Alert.status == "resolved").count()
    
    response_rate = 0
    total_alerts = active_alerts + resolved_alerts
    if total_alerts > 0:
        response_rate = round((resolved_alerts / total_alerts) * 100, 1)
        
    disaster_counts = db.query(Alert.disaster_type, func.count(Alert.id)).group_by(Alert.disaster_type).all()
    disaster_breakdown = {k: v for k, v in disaster_counts}
    
    severity_counts = db.query(Alert.severity, func.count(Alert.id)).group_by(Alert.severity).all()
    severity_breakdown = {k: v for k, v in severity_counts}

    return {
        "total_posts": total_posts,
        "total_disasters": total_disasters,
        "active_alerts": active_alerts,
        "response_rate": response_rate,
        "disaster_breakdown": disaster_breakdown,
        "severity_breakdown": severity_breakdown,
        "total_records": total_posts + total_alerts,
        "system_health": "Optimal"
    }

@app.get("/api/posts")
def get_posts(db: Session = Depends(get_db)):
    posts = db.query(Post).order_by(Post.timestamp.desc()).limit(50).all()
    simulator = Simulator()
    result = []
    for p in posts:
        result.append({
            "id": p.id,
            "username": p.username,
            "platform": p.platform,
            "text": p.text,
            "location": p.location,
            "coords": simulator.location_coords.get(p.location, [20.5937, 78.9629]),
            "timestamp": p.timestamp.isoformat(),
            "is_disaster": p.is_disaster,
            "disaster_type": p.disaster_type,
            "severity": p.severity,
            "confidence": p.confidence,
            "summary": p.summary,
            "keywords": p.keywords.split(",") if p.keywords else []
        })
    return result

@app.put("/api/alerts/{alert_id}/acknowledge")
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert:
        alert.acknowledged = True
        alert.status = "acknowledged"
        db.commit()
        return {"status": "success", "id": alert_id}
    return {"status": "error", "message": "not found"}

@app.put("/api/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: int, note: str, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert:
        alert.status = "resolved"
        alert.officer_note = note
        db.commit()
        return {"status": "success", "id": alert_id}
    return {"status": "error", "message": "not found"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        
@app.get("/")
@app.get("/dashboard")
@app.get("/admin")
def read_root():
    return FileResponse("frontend/index.html")

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
