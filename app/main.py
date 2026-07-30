import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.ai import ai_service
from app.models import ChatRequest, ChatResponse
from app.prompts import build_system_prompt

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title='Booking AI Prototype',
    version='1.0.0',
)

app.mount(
    '/static',
    StaticFiles(directory=BASE_DIR / 'static'),
    name='static',
)

templates = Jinja2Templates(
    directory=BASE_DIR / 'templates',
)


@app.get(
    '/',
    response_class=HTMLResponse,
)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name='index.html',
    )


@app.post(
    '/api/chat',
    response_model=ChatResponse,
)
async def chat(request: ChatRequest) -> ChatResponse:
    system_prompt = build_system_prompt(request.passport_received)

    if request.passport_received:
        history = [
            {'role': msg.role, 'content': msg.content}
            for msg in request.messages[:-1]
        ]
    else:
        history = []

    user_message = request.messages[-1].content

    response = ai_service.get_response(
        system_prompt=system_prompt,
        history=history,
        user_message=user_message,
    )
    return ChatResponse(response=response)


@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.exception('Unhandled exception.')
    return JSONResponse(
        status_code=500,
        content={
            'detail': (
                'Произошла внутренняя ошибка сервера. '
                'Попробуйте позже.'
            ),
        },
    )