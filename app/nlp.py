
import os
import re
from typing import Dict, Tuple
from langdetect import detect, DetectorFactory
from nltk.corpus import stopwords
from nltk.stem.snowball import SnowballStemmer
from nltk import download as nltk_download

from .config import (
    USE_OPENAI, USE_HF, OPENAI_MODEL, HF_ZERO_SHOT_MODEL,
    DEFAULT_LANGUAGE, COMPANY_NAME, REPLY_SIGNATURE_PT, REPLY_SIGNATURE_EN
)

# Ensure deterministic langdetect
DetectorFactory.seed = 0

# Prepare NLTK stopwords (download quietly if missing)
try:
    _ = stopwords.words("english")
except LookupError:
    nltk_download("stopwords")

SUPPORTED_LANGS = {"pt": "portuguese", "en": "english"}

def detect_language(text: str) -> str:
    try:
        lang = detect(text)
        if lang in ("pt", "pt-br", "pt-pt"):
            return "pt"
        if lang.startswith("en"):
            return "en"
        # Fallback to default if other language
        return DEFAULT_LANGUAGE
    except Exception:
        return DEFAULT_LANGUAGE

def preprocess(text: str, lang: str) -> str:
    lang_key = SUPPORTED_LANGS.get(lang, "english")
    sw = set(stopwords.words(lang_key))
    stemmer = SnowballStemmer("portuguese" if lang == "pt" else "english")

    # Lowercase and basic normalization
    t = re.sub(r"\s+", " ", text.lower()).strip()
    tokens = re.findall(r"[a-záéíóúâêôãõç]+", t) if lang == "pt" else re.findall(r"[a-z']+", t)
    tokens = [stemmer.stem(tok) for tok in tokens if tok not in sw]
    return " ".join(tokens)[:5000]

# ---------------- Rule-based fallback ----------------
PT_PRODUCTIVE_HINTS = [
    "status", "atualiza", "suport", "erro", "anex", "fatura", "boleto", "agendar",
    "prazo", "urgente", "nota fiscal", "reembolso", "assinatura", "cadastro",
    "senha", "acesso", "falha", "bug", "ajuda", "pendente", "protocolo", "ticket"
]
EN_PRODUCTIVE_HINTS = [
    "status", "update", "support", "error", "invoice", "bill", "schedule",
    "deadline", "urgent", "receipt", "refund", "subscription", "signup",
    "password", "access", "failure", "bug", "help", "pending", "case", "ticket"
]

def rule_based_classify(text: str, lang: str) -> Tuple[str, float, str]:
    tx = text.lower()
    hints = PT_PRODUCTIVE_HINTS if lang == "pt" else EN_PRODUCTIVE_HINTS
    score = 0.0
    rationale = []
    for h in hints:
        if h in tx:
            score += 0.07
            rationale.append(h)
    # Questions / action verbs as signal
    if "?" in tx or any(w in tx for w in ["favor", "por gentileza", "could you", "please", "poderia", "preciso"]):
        score += 0.15
        rationale.append("question/please")
    score = min(score, 0.95)
    category = "Produtivo" if score >= 0.25 else "Improdutivo"
    return category, score, f"rule-based keywords: {', '.join(rationale) or 'none'}"

# ---------------- AI providers ----------------
def hf_zero_shot(text: str) -> Tuple[str, float, str]:
    import requests
    api_token = os.getenv("HUGGINGFACEHUB_API_TOKEN")
    if not api_token:
        raise RuntimeError("Missing HUGGINGFACEHUB_API_TOKEN")
    endpoint = f"https://api-inference.huggingface.co/models/{HF_ZERO_SHOT_MODEL}"
    labels = ["Produtivo", "Improdutivo"]
    payload = {
        "inputs": text,
        "parameters": {"candidate_labels": labels, "multi_label": False}
    }
    headers = {"Authorization": f"Bearer {api_token}"}
    r = requests.post(endpoint, headers=headers, json=payload, timeout=30)
    r.raise_for_status()
    data = r.json()
    # Unify result
    if isinstance(data, dict) and "labels" in data and "scores" in data:
        label = data["labels"][0]
        score = float(data["scores"][0])
        return label, score, f"HuggingFace zero-shot ({HF_ZERO_SHOT_MODEL})"
    # Some endpoints return list
    if isinstance(data, list) and data and "labels" in data[0]:
        label = data[0]["labels"][0]
        score = float(data[0]["scores"][0])
        return label, score, f"HuggingFace zero-shot ({HF_ZERO_SHOT_MODEL})"
    raise RuntimeError(f"Unexpected HF response: {data}")

def openai_classify_and_reply(text: str, lang: str) -> Tuple[str, float, str]:
    from openai import OpenAI
    client = OpenAI()
    system = (
        "Você é um assistente de triagem de emails para uma grande empresa financeira. "
        "Classifique cada mensagem como 'Produtivo' ou 'Improdutivo' e em seguida gere uma resposta breve e profissional. "
        "Responda no mesmo idioma do usuário. "
        "Se for Produtivo, peça os dados mínimos que faltarem (ex.: número de protocolo, CPF/CNPJ, anexo). "
        "Se for Improdutivo, agradeça e encerre educadamente sem pedir mais informações."
    )
    user_prompt = f"Email:\n'''{text[:6000]}'''\n\nResponda em JSON com chaves: category (Produtivo/Improdutivo), confidence (0-1), reply."
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role":"system","content":system},{"role":"user","content":user_prompt}],
        temperature=0.2,
        max_tokens=250
    )
    content = resp.choices[0].message.content
    # Try to parse JSON
    import json
    try:
        data = json.loads(content)
        category = data.get("category","Produtivo")
        confidence = float(data.get("confidence", 0.7))
        reply = data.get("reply","")
        return category, confidence, reply
    except Exception:
        # Fallback basic parsing
        cat = "Produtivo" if "Produtivo" in content else ("Improdutivo" if "Improdutivo" in content else "Produtivo")
        return cat, 0.7, content

def generate_template_reply(category: str, lang: str, company: str = COMPANY_NAME) -> str:
    if lang == "pt":
        if category == "Produtivo":
            return (
                "Olá! Obrigado pelo contato. Para ajudá-lo(a) com mais agilidade, poderia confirmar: "
                "• número do protocolo (se houver)\n• CPF/CNPJ do titular\n• anexos/referências relevantes\n\n"
                f"Assim que recebermos as informações, daremos sequência no atendimento.\\n\\n{REPLY_SIGNATURE_PT}"
            )
        else:
            return (
                "Olá! Agradecemos a sua mensagem. Registramos seu contato. "
                "Se precisar de suporte ou tiver alguma solicitação, estamos à disposição.\\n\\n"
                f"{REPLY_SIGNATURE_PT}"
            )
    else:
        if category == "Produtivo":
            return (
                "Hello! Thanks for reaching out. To assist you faster, could you please share: "
                "• case/ticket number (if any)\\n• tax ID\\n• any relevant attachments\\n\\n"
                "Once we have these details, we will proceed promptly.\\n\\n"
                f"{REPLY_SIGNATURE_EN}"
            )
        else:
            return (
                "Hello! Thank you for your message. We appreciate it. "
                "If you need assistance or have any request, we're here to help.\\n\\n"
                f"{REPLY_SIGNATURE_EN}"
            )

def classify_and_respond(text: str) -> Dict:
    lang = detect_language(text)
    clean = preprocess(text, lang)

    # Try OpenAI (does both)
    if USE_OPENAI:
        try:
            category, confidence, reply = openai_classify_and_reply(text, lang)
            return {
                "category": category,
                "confidence": round(float(confidence), 3),
                "reply": reply,
                "provider": "openai",
                "language": lang,
            }
        except Exception as e:
            # continue to HF fallback
            pass

    # Try HF zero-shot for classification + template for reply
    if USE_HF:
        try:
            category, score, rationale = hf_zero_shot(text)
            reply = generate_template_reply(category, lang)
            return {
                "category": category,
                "confidence": round(float(score), 3),
                "reply": reply,
                "provider": f"huggingface:{HF_ZERO_SHOT_MODEL}",
                "language": lang,
            }
        except Exception as e:
            pass

    # Rule-based fallback
    category, score, rationale = rule_based_classify(text, lang)
    reply = generate_template_reply(category, lang)
    return {
        "category": category,
        "confidence": round(float(score), 3),
        "reply": reply,
        "provider": "rule-based",
        "language": lang,
    }
