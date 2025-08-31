
import os
from fastapi import FastAPI, Request, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.cors import CORSMiddleware

from .parsers import read_text_from_pdf, read_text_from_txt
from .nlp import classify_and_respond
from .config import MAX_TEXT_CHARS, COMPANY_NAME

app = FastAPI(title="AutoU Email Assistant", version="1.0.0")

# Static & templates
static_dir = os.path.join(os.path.dirname(__file__), "static")
templates_dir = os.path.join(os.path.dirname(__file__), "templates")
app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)

# CORS (optional, helpful for external UI)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "company": COMPANY_NAME})

@app.post("/process")
async def process(
    request: Request,
    email_text: str = Form(default=""),
    file: UploadFile = File(default=None),
):
    raw_text = (email_text or "").strip()
    if file and file.filename:
        content = await file.read()
        if file.filename.lower().endswith(".pdf"):
            raw_text = read_text_from_pdf(content)
        else:
            raw_text = read_text_from_txt(content)
    if not raw_text:
        return JSONResponse({"error":"Nenhum conteúdo encontrado. Insira texto ou envie um arquivo .txt/.pdf."}, status_code=400)

    raw_text = raw_text[:MAX_TEXT_CHARS]
    result = classify_and_respond(raw_text)
    result.update({"excerpt": raw_text[:500]})
    return JSONResponse(result)
