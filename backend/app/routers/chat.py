from __future__ import annotations

import json
from typing import Any, Dict, List

import anthropic
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Room
from app.services.priority import bulk_recalculate

router = APIRouter(prefix="/api", tags=["chat"])

client = anthropic.Anthropic()

SYSTEM_PROMPT = """あなたはホテル清掃管理システム「Jtas」のAIアシスタントです。
ツールを使って部屋の情報を取得し、清掃スタッフの質問に日本語で簡潔に答えてください。
部屋の状態・清掃優先度・VIP客の情報などを正確に回答してください。"""

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "get_rooms",
        "description": "部屋一覧を取得する。status（vacant/occupied/cleaning/inspected/out_of_order）やfloorでフィルタリング可能",
        "input_schema": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "description": "フィルタするステータス",
                    "enum": ["vacant", "occupied", "cleaning", "inspected", "out_of_order"],
                },
                "floor": {
                    "type": "integer",
                    "description": "フィルタする階数",
                },
            },
        },
    },
    {
        "name": "get_top_rooms",
        "description": "清掃優先度が高い上位N室を取得する",
        "input_schema": {
            "type": "object",
            "properties": {
                "n": {
                    "type": "integer",
                    "description": "取得する部屋数（デフォルト3）",
                },
            },
            "required": ["n"],
        },
    },
]


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


def _execute_tool(name: str, tool_input: Dict[str, Any], db: Session) -> str:
    if name == "get_rooms":
        query = db.query(Room)
        status = tool_input.get("status")
        floor = tool_input.get("floor")
        if status:
            query = query.filter(Room.status == status)
        if floor:
            query = query.filter(Room.floor == floor)
        rooms = bulk_recalculate(query.all())
        result = [
            {
                "room_number": r.room_number,
                "floor": r.floor,
                "status": r.status,
                "priority_score": r.priority_score,
                "is_vip": r.is_vip,
                "is_stay": r.is_stay,
            }
            for r in rooms
        ]
        return json.dumps(result, ensure_ascii=False)

    if name == "get_top_rooms":
        n = tool_input.get("n", 3)
        rooms = db.query(Room).filter(Room.status.in_(["vacant", "occupied"])).all()
        rooms = bulk_recalculate(rooms)[:n]
        result = [
            {
                "room_number": r.room_number,
                "floor": r.floor,
                "status": r.status,
                "priority_score": r.priority_score,
                "is_vip": r.is_vip,
            }
            for r in rooms
        ]
        return json.dumps(result, ensure_ascii=False)

    return json.dumps({"error": f"Unknown tool: {name}"})


@router.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest, db: Session = Depends(get_db)):
    messages: List[Dict[str, Any]] = [{"role": "user", "content": body.message}]

    while True:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            reply = next((b.text for b in response.content if b.type == "text"), "")
            return ChatResponse(reply=reply)

        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                result = _execute_tool(block.name, block.input, db)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })

        messages.append({"role": "user", "content": tool_results})
