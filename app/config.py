
import os

# Feature flags / provider selection
USE_OPENAI = bool(os.getenv("OPENAI_API_KEY"))
USE_HF = bool(os.getenv("HUGGINGFACEHUB_API_TOKEN"))

# Models / endpoints (feel free to change)
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
HF_ZERO_SHOT_MODEL = os.getenv("HF_ZERO_SHOT_MODEL", "joeddav/xlm-roberta-large-xnli")

# App options
MAX_TEXT_CHARS = int(os.getenv("MAX_TEXT_CHARS", "8000"))
DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "pt")  # 'pt' or 'en'
COMPANY_NAME = os.getenv("COMPANY_NAME", "AutoU")
REPLY_SIGNATURE_PT = os.getenv("REPLY_SIGNATURE_PT", "Atenciosamente,\nEquipe de Suporte")
REPLY_SIGNATURE_EN = os.getenv("REPLY_SIGNATURE_EN", "Best regards,\nSupport Team")
