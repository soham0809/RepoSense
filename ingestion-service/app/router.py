import os
import uuid
import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
import pika

router = APIRouter()

class IngestRequest(BaseModel):
    repo_url: HttpUrl
    branch: str | None = "main"
    user_id: str | None = None

class IngestResponse(BaseModel):
    job_id: str
    status: str = "queued"


def get_rabbit_channel():
    url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
    params = pika.URLParameters(url)
    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(queue="ingest_jobs", durable=True)
    return connection, channel

@router.post("/ingest", response_model=IngestResponse)
def enqueue_ingest(req: IngestRequest):
    job_id = str(uuid.uuid4())
    payload = {
        "job_id": job_id,
        "user_id": req.user_id,
        "repo_url": str(req.repo_url),
        "branch": req.branch or "main",
    }
    try:
        conn, ch = get_rabbit_channel()
        ch.basic_publish(
            exchange="",
            routing_key="ingest_jobs",
            body=json.dumps(payload),
            properties=pika.BasicProperties(delivery_mode=2),
        )
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Queue error: {e}")
    return IngestResponse(job_id=job_id)
