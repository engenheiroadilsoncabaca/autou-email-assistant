
# AutoU Email Assistant (PT/EN)

Aplicação web simples para **classificar emails** (Produtivo/Improdutivo) e **sugerir respostas automáticas** usando IA.

> Interface: HTML (Tailwind + HTMX) · Backend: FastAPI · NLP: OpenAI **ou** Hugging Face (fallback para regras) · Deploy: Render/Heroku/Hugging Face Spaces/Docker.

---

## 🎯 Funcionalidades
- Upload de `.txt`/`.pdf` ou colagem direta do texto
- Pré-processamento (remoção de stopwords + stemming PT/EN)
- Classificação por IA (OpenAI ou Hugging Face Zero‑Shot). Sem API keys → classificador por regras.
- Geração de **resposta automática** no idioma do email (PT/EN)
- UI agradável e responsiva

---

## 🗂️ Estrutura
```
autou-email-assistant/
  app/
    main.py            # FastAPI + rotas
    nlp.py             # Classificação e resposta (OpenAI/HF/rule-based)
    parsers.py         # Leitura de PDF/TXT
    config.py          # Config e flags
    templates/index.html
    static/
      style.css
      logo.svg
  sample_emails/       # Exemplos
  tests/test_nlp.py
  requirements.txt
  Procfile
  render.yaml
  .env.example
  README.md
  Dockerfile
  runtime.txt
```

---

## 🚀 Rodando localmente (Python 3.11+)
```bash
git clone <seu-fork-ou-repo>.git
cd autou-email-assistant
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# (opcional) setar providers de IA
export OPENAI_API_KEY=sk-...
# ou
export HUGGINGFACEHUB_API_TOKEN=hf_...

uvicorn app.main:app --reload
```
Acesse em: http://127.0.0.1:8000

---

## 🔑 Qualidade de IA (opcional mas recomendado)
- **OpenAI** (classifica e gera resposta): set `OPENAI_API_KEY` (e opcional `OPENAI_MODEL`).
- **Hugging Face Inference API** (zero-shot): set `HUGGINGFACEHUB_API_TOKEN` (e opcional `HF_ZERO_SHOT_MODEL`).  
Modelo default: `joeddav/xlm-roberta-large-xnli` (suporte multilíngue).

Sem chaves → usa heurística por palavras‑chave.

---

## ☁️ Deploy (Render – simples)
1. Publique este repositório no GitHub (público).
2. Crie um serviço **Web Service** no [Render](https://render.com/):
   - Runtime: `Python`
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port ${PORT}`
   - (Opcional) Configure env vars: `OPENAI_API_KEY` e/ou `HUGGINGFACEHUB_API_TOKEN`
3. O `Procfile` e `render.yaml` já estão preparados.

### Heroku
```bash
heroku create
heroku buildpacks:add heroku/python
heroku config:set OPENAI_API_KEY=...
git push heroku main
```
O `Procfile` e `runtime.txt` ajudam no deploy.

### Hugging Face Spaces (FastAPI)
- Crie um Space (SDK: **Docker**).
- Use o `Dockerfile` incluído; configure as env vars no Space.

---

## 🧪 Testes
```bash
pytest -q
```

---

## 📹 Roteiro do Vídeo (3–5 min)
1. **Introdução** (0:30) – Quem é você + objetivo do case.
2. **Demo** (3:00) – Abrir a app, colar/selecionar arquivos (TXT/PDF), mostrar categoria e resposta.
3. **Técnico** (1:00) – Explicar pipeline: parsing → preprocess → classificação (OpenAI/HF/fallback) → geração de resposta.
4. **Conclusão** (0:30) – Pontos fortes e próximos passos (afinamento do classificador, feedback loop, métricas).

---

## ⚙️ Configuração
Variáveis de ambiente úteis:
- `OPENAI_API_KEY`, `OPENAI_MODEL`
- `HUGGINGFACEHUB_API_TOKEN`, `HF_ZERO_SHOT_MODEL`
- `COMPANY_NAME`, `MAX_TEXT_CHARS`, `DEFAULT_LANGUAGE`
- `REPLY_SIGNATURE_PT`, `REPLY_SIGNATURE_EN`

Edite mensagens e prompts em `app/nlp.py` conforme políticas da empresa.

---

## 📄 Licença
MIT
