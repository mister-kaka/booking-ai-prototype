from typing import Literal
from pydantic import BaseModel, Field, field_validator

class ChatMessage(BaseModel):
    role: Literal['user', 'assistant']
    content: str = Field(..., min_length=1, max_length=2000)

class ChatRequest(BaseModel):
    passport_received: bool
    messages: list[ChatMessage] = Field(..., min_length=1)

    @field_validator('messages')
    @classmethod
    def validate_roles(cls, messages: list[ChatMessage]) -> list[ChatMessage]:
        for msg in messages:
            if msg.role not in ('user', 'assistant'):
                raise ValueError(f'Invalid role: {msg.role}')
        return messages

class ChatResponse(BaseModel):
    response: str