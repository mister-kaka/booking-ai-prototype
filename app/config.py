import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    openai_model: str

    def __post_init__(self) -> None:
        if not self.openai_api_key:
            raise ValueError('OPENAI_API_KEY is not set in .env')

settings = Settings(
    openai_api_key=os.getenv('OPENAI_API_KEY', ''),
    openai_model=os.getenv('OPENAI_MODEL', 'gpt-4o-mini'),
)