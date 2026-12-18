"""Run python sync.py after editing shared content. No build step on the server."""
from pathlib import Path
import re
from html import escape

ROOT = Path(__file__).parent
jobs = [
    [
        "Scaled hybrid RAG and GraphRAG search to 15,000+ queries a day for 1,200+ users with FastAPI, Neo4j, ChromaDB and Redis RQ. Evaluated 400 queries with Ragas and reduced hallucinations by 22% and latency by 35%.",
        "Deployed speaker identification with PyTorch and ECAPA-TDNN, reaching 94% accuracy across 250+ users. Built speech services with Whisper, Bark and Coqui TTS.",
        "Improved satellite and atmospheric data ingestion throughput by 40% using asyncio, multithreading and MongoDB bulk writes.",
    ],
    [
        "Built AML screening for 30,000+ entities using sanctions, adverse media and risk scores. Integrated 200+ OpenSanctions datasets and classified news with DistilBERT and SVM, improving high-risk detection by 28% and cutting manual review effort by 65%.",
        "Deployed identity verification APIs and a YOLO11 barcode pipeline with over 95% field extraction accuracy. Automated data collection from 150+ government portals.",
    ],
    [
        "Built Talk2DB to translate natural language into validated PostgreSQL, MySQL and MongoDB queries. Connected 13+ ML services through a Django gateway and integrated anomaly detection that reduced false positives by 37%.",
        "Processed two road inspection feeds with six YOLOv8 models. Built a facial recognition pipeline for 50 CCTV streams using RetinaFace, ArcFace and Qdrant.",
    ],
    [
        "Trained XGBoost and random forest models that predicted churn with 91% accuracy and reduced retention costs by 15%.",
        "Improved support ticket routing efficiency by 30% with TF-IDF and logistic regression.",
    ],
]
repos = [
    ("rag-tenant-isolation-demo", "Multi-tenant RAG", "Retrieval", "36 tests passed",
     "Each customer searches a separate collection of IT tickets. FastAPI checks the tenant key before ChromaDB retrieves any text for Ollama.",
     ["Tenant key", "Collection", "Local LLM"],
     "A request for another tenant’s documents returns HTTP 403 before retrieval. The tests cover authorization, retrieval and prompt filtering with mocked generation. Separate scripts configure Phi-2 QLoRA training and ROUGE-L evaluation."),
    ("Voicy", "Voicy", "Speech", "10 languages",
     "Type a message and send translated speech into Google Meet or Microsoft Teams through a virtual microphone.",
     ["Typed text", "Translation", "Audio stream"],
     "FastAPI streams speech one clause at a time over WebSockets. An offline engine handles local synthesis and SQLite records latency. The project includes 28 tests."),
    ("job_applier", "Job application automation", "Automation", "27+ job boards",
     "Collect job listings from several platforms, remove duplicates and draft screening responses with local models.",
     ["Playwright", "MongoDB", "Ollama"],
     "Playwright collects listings from boards including Ashby, Greenhouse and Lever. MongoDB stores records, Qwen and Gemma draft responses, and DNS checks validate email domains."),
]
skills = {
    "genai": ["LangChain", "LangGraph", "LlamaIndex", "RAG", "GraphRAG", "Neo4j", "ChromaDB", "Qdrant", "Ragas", "Ollama", "QLoRA"],
    "speech": ["ECAPA-TDNN", "Wav2Vec2", "Whisper", "Bark / Coqui TTS", "Speaker identification", "Speaker diarization"],
    "vision": ["YOLOv8 / YOLO11", "OpenCV", "RetinaFace", "ArcFace", "PaddleOCR", "Tesseract"],
    "ml": ["PyTorch", "TensorFlow", "scikit-learn", "DistilBERT", "SVM", "XGBoost"],
    "backend": ["Python", "FastAPI", "Django", "Docker", "AWS", "MongoDB", "PostgreSQL", "Redis", "WebSockets", "pytest", "GitHub Actions", "SQL"],
}

def projects():
    cards = []
    for repo, name, domain, metric, intro, steps, note in repos:
        flow = "".join(f"<li>{escape(step)}</li>" for step in steps)
        screenshot = '<a href="images/voicy.png"><img loading="lazy" src="images/voicy.png" width="900" height="700" alt="Voicy text input, voice, speed and pitch controls"></a>' if repo == "Voicy" else ""
        cards.append(f"""
  <article class="repo">
    <div class="repo-meta"><span>{domain}</span><span>{metric}</span></div>
    <h4>{escape(name)}</h4>
    <p>{escape(intro)}</p>
    <details>
      <summary>How it works</summary>
      <ol>{flow}</ol>
      <p>{escape(note)}</p>{screenshot}
    </details>
    <a class="repo-link" data-name="{escape(name)}" href="https://github.com/abhish12345/{repo}" target="_blank" rel="noopener noreferrer" aria-label="View {escape(name)} on GitHub">View on GitHub ↗</a>
  </article>""")
    return '<h3 class="work-label">Personal projects</h3><div class="repos">' + "".join(cards) + '\n</div>\n<h3 class="work-label">Professional case studies</h3>'

def render(filename):
    page = ROOT / filename
    text = page.read_text(encoding="utf8")
    hacker = filename == "hacker.html"
    def block(key, content):
        nonlocal text
        left, right = f"<!-- shared:{key} -->", f"<!-- /shared:{key} -->"
        start = text.index(left) + len(left)
        text = text[:start] + content + text[text.index(right, start):]
    block("projects", projects())
    for i, job in enumerate(jobs):
        values = list(map(escape, job))
        block(f"job{i}", "".join(f"<li>{line}</li>" for line in values) if hacker else " ".join(values))
    if hacker:
        items = [f'<li class="skill" data-cat="{cat}"><span aria-hidden="true">+</span>{label}</li>'
                 for cat, labels in skills.items() for label in labels]
        text = re.sub(r'(<ul class="skill-grid" id="skill-grid">).*?</ul>',lambda m:m[1]+"\n"+"\n".join(items)+"\n</ul>",text,flags=re.S)
        for cat, count in [("all",len(items))]+[(k,len(v)) for k,v in skills.items()]:
            text = re.sub(f'(data-skill-filter="{cat}"[^<]+<span>)[0-9]+',lambda m:m[1]+str(count),text)
        text = re.sub('Showing all [0-9]+ capabilities', f'Showing all {len(items)} capabilities',text)
    else:
        tags = iter(skills.values())
        def replace_tags(m):
            if "HTML5" in m[0]:
                return m[0]
            return '<div class="skill-tags">'+"".join(f'<span class="skill-tag">{v}</span>' for v in next(tags))+'</div>'
        text = re.sub('<div class="skill-tags">.*?</div>',replace_tags,text,flags=re.S)
    page.write_text(text, encoding="utf8")

if __name__ == "__main__":
    render("index.html")
    render("hacker.html")
