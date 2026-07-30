import logging

from openai import APIStatusError, APIConnectionError, RateLimitError, OpenAI

from app.config import settings

logger = logging.getLogger(__name__)


class AIService:
    """Сервис для взаимодействия с языковой моделью через Groq API."""

    def __init__(self) -> None:
        self._client = OpenAI(
            api_key=settings.openai_api_key,
            base_url='https://api.groq.com/openai/v1',
        )
        self._model = settings.openai_model

    def get_response(
        self,
        system_prompt: str,
        history: list[dict[str, str]],
        user_message: str,
    ) -> str:
        """Генерирует ответ модели на основе системного промпта и истории.

        Args:
            system_prompt: Системный промпт с текущим статусом.
            history: История сообщений в формате [{'role': ..., 'content': ...}].
            user_message: Новое сообщение пользователя.

        Returns:
            Строка с ответом модели или сообщение об ошибке.
        """
        messages: list[dict[str, str]] = [
            {'role': 'system', 'content': system_prompt},
        ]
        messages.extend(history)
        messages.append({'role': 'user', 'content': user_message})

        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=0.7,
            )
            return response.choices[0].message.content

        except RateLimitError:
            logger.warning('Groq rate limit exceeded.')
            return (
                'Слишком много запросов. '
                'Пожалуйста, подождите несколько секунд и попробуйте снова.'
            )

        except APIConnectionError:
            logger.error('Failed to connect to Groq API.')
            return (
                'Не удалось подключиться к серверу. '
                'Пожалуйста, проверьте соединение и попробуйте снова.'
            )

        except APIStatusError as exc:
            logger.error(
                'Groq API returned error: %s %s',
                exc.status_code,
                exc.message,
            )
            if exc.status_code == 401:
                return (
                    'Ошибка авторизации. '
                    'Пожалуйста, обратитесь к администратору.'
                )
            return (
                'Сервис временно недоступен. '
                'Пожалуйста, попробуйте позже.'
            )

        except Exception:
            logger.exception('Unexpected error while calling Groq API.')
            return (
                'Извините, сейчас не удалось получить ответ. '
                'Пожалуйста, попробуйте немного позже.'
            )


ai_service = AIService()