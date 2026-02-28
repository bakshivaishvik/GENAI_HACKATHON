"""
ResearchHub AI – Advanced Agentic Flask Backend (Free Resources)
----------------------------------------------------------------
Features:
- User auth (JWT)
- PDF upload & text extraction
- Vector search with ChromaDB + sentence-transformers
- Multi‑agent orchestration (planning, retrieval, verification, governance)
- Bias detection via simulated agent debate (Groq)
- Multilingual support (MyMemory API – free tier)
- Provenance logging (SQLite)
- IRB / Grant copilot (template + Groq)

Environment variables (set in .env):
    GROQ_API_KEY           – from console.groq.com
    SECRET_KEY              – for JWT
    MYMEMORY_EMAIL          – optional, for MyMemory API (increases limit)
    DATABASE_URL            – optional, defaults to sqlite:///researchhub.db
"""

import os
import json
import uuid
import datetime
import hashlib
from functools import wraps
from typing import List, Dict, Any

# Flask & extensions
from flask import Flask, request, jsonify, g
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

# File upload & PDF processing
from werkzeug.utils import secure_filename
import PyPDF2

# Vector database & embeddings
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

# Groq client
import groq

# Translation (free MyMemory API)
import requests

# Environment
from dotenv import load_dotenv

# ----------------------------------------------------------------------
# Load environment variables
# ----------------------------------------------------------------------
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
MYMEMORY_EMAIL = os.getenv("MYMEMORY_EMAIL", "")  # optional, for higher limits

# ----------------------------------------------------------------------
# Flask app configuration
# ----------------------------------------------------------------------
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///researchhub.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = datetime.timedelta(days=1)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)
jwt = JWTManager(app)
CORS(app, origins=["http://localhost:3000", "http://localhost:5173"])

# ----------------------------------------------------------------------
# Initialize free services
# ----------------------------------------------------------------------
# Groq client
groq_client = groq.Groq(api_key=GROQ_API_KEY)

# Sentence transformer for embeddings (local)
embedder = SentenceTransformer('all-MiniLM-L6-v2')

# ChromaDB client (persistent in ./chroma_data)
chroma_client = chromadb.PersistentClient(path="./chroma_data")
# Create or get collection for papers
paper_collection = chroma_client.get_or_create_collection(
    name="research_papers",
    metadata={"hnsw:space": "cosine"}
)

# ----------------------------------------------------------------------
# Database Models
# ----------------------------------------------------------------------
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    workspaces = db.relationship('Workspace', backref='owner', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Workspace(db.Model):
    __tablename__ = 'workspaces'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    papers = db.relationship('Paper', backref='workspace', lazy=True)
    conversations = db.relationship('Conversation', backref='workspace', lazy=True)

class Paper(db.Model):
    __tablename__ = 'papers'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    authors = db.Column(db.String(500))
    abstract = db.Column(db.Text)
    content_text = db.Column(db.Text)          # extracted full text
    url = db.Column(db.String(500))
    pdf_path = db.Column(db.String(500))       # local path if uploaded
    workspace_id = db.Column(db.Integer, db.ForeignKey('workspaces.id'), nullable=False)
    # ChromaDB document ID (for vector reference)
    chroma_id = db.Column(db.String(100), unique=True)

class Conversation(db.Model):
    __tablename__ = 'conversations'
    id = db.Column(db.Integer, primary_key=True)
    workspace_id = db.Column(db.Integer, db.ForeignKey('workspaces.id'), nullable=False)
    user_message = db.Column(db.Text, nullable=False)
    bot_response = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class ProvenanceLog(db.Model):
    """Tracks all AI actions and data transformations."""
    __tablename__ = 'provenance_logs'
    id = db.Column(db.Integer, primary_key=True)
    agent_name = db.Column(db.String(50))
    action = db.Column(db.String(200))
    input_data = db.Column(db.Text)
    output_data = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    workspace_id = db.Column(db.Integer, db.ForeignKey('workspaces.id'), nullable=True)

with app.app_context():
    db.create_all()

# ----------------------------------------------------------------------
# Helper functions
# ----------------------------------------------------------------------
def log_provenance(agent, action, input_data, output_data, user_id=None, workspace_id=None):
    """Store a provenance trail."""
    log = ProvenanceLog(
        agent_name=agent,
        action=action,
        input_data=json.dumps(input_data, default=str),
        output_data=json.dumps(output_data, default=str),
        user_id=user_id,
        workspace_id=workspace_id
    )
    db.session.add(log)
    db.session.commit()

def embed_text(text: str) -> List[float]:
    """Generate embedding for a text (return as list)."""
    return embedder.encode(text).tolist()

def extract_text_from_pdf(pdf_path):
    """Extract text from a PDF file using PyPDF2."""
    text = ""
    with open(pdf_path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def translate_text(text: str, target_lang='en') -> str:
    """
    Translate text using MyMemory API (free, 5000 words/day).
    If MYMEMORY_EMAIL is set, it increases the limit.
    """
    if not text.strip():
        return text
    url = "https://api.mymemory.translated.net/get"
    params = {
        'q': text[:500],  # limit to 500 chars per request (MyMemory free limit)
        'langpair': f'auto|{target_lang}',
        'de': MYMEMORY_EMAIL if MYMEMORY_EMAIL else ''
    }
    try:
        resp = requests.get(url, params=params, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            if data['responseStatus'] == 200:
                return data['responseData']['translatedText']
    except Exception as e:
        print(f"Translation error: {e}")
    return text  # fallback

def call_groq(system: str, user: str, temperature=0.3) -> str:
    """Call Groq Llama 3.3 70B and return response."""
    try:
        response = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            model="llama-3.3-70b-versatile",
            temperature=temperature,
            max_tokens=2000
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"[Groq error: {e}]"

# ----------------------------------------------------------------------
# Authentication Endpoints
# ----------------------------------------------------------------------
# Add this before your routes
@app.before_request
def log_request_info():
    print(f"Request: {request.method} {request.path}")
    print(f"Headers: {dict(request.headers)}")
    if request.method in ['POST', 'PUT']:
        print(f"Body: {request.get_json(silent=True)}")

@app.route('/api/register', methods=['POST'])   
def register():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 409

    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User created successfully'}), 201

# Add this to your login endpoint to see what's being returned
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    user = User.query.filter_by(email=email).first()
    
    print(f"Login attempt for email: {email}")  # Debug log
    print(f"User found: {user is not None}")    # Debug log
    
    if not user or not user.check_password(password):
        print("Invalid credentials")  # Debug log
        return jsonify({'error': 'Invalid credentials'}), 401

    # Convert user.id to string when creating token
    access_token = create_access_token(identity=str(user.id))
    print(f"Token created for user {user.id}: {access_token[:20]}...")  # Debug log
    
    response = jsonify({'access_token': access_token, 'token_type': 'bearer'})
    print(f"Login response: {response.get_json()}")  # Debug log
    return response, 200

# ----------------------------------------------------------------------
# Workspace Management
# ----------------------------------------------------------------------
@app.route('/api/workspaces', methods=['GET'])
@jwt_required()
def get_workspaces():
    user_id = get_jwt_identity()
    workspaces = Workspace.query.filter_by(user_id=user_id).all()
    return jsonify([{'id': w.id, 'name': w.name} for w in workspaces]), 200

@app.route('/api/workspaces', methods=['POST'])
@jwt_required()
def create_workspace():
    user_id = get_jwt_identity()
    data = request.get_json()
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Workspace name required'}), 400
    workspace = Workspace(name=name, user_id=user_id)
    db.session.add(workspace)
    db.session.commit()
    return jsonify({'id': workspace.id, 'name': workspace.name}), 201

# ----------------------------------------------------------------------
# Paper Import (Upload PDF)
# ----------------------------------------------------------------------
@app.route('/api/upload', methods=['POST'])
@jwt_required()
def upload_pdf():
    user_id = get_jwt_identity()
    workspace_id = request.form.get('workspace_id')
    if not workspace_id:
        return jsonify({'error': 'workspace_id required'}), 400

    workspace = Workspace.query.filter_by(id=workspace_id, user_id=user_id).first()
    if not workspace:
        return jsonify({'error': 'Workspace not found'}), 404

    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400

    filename = secure_filename(file.filename)
    ext = filename.rsplit('.', 1)[-1].lower()
    if ext != 'pdf':
        return jsonify({'error': 'Only PDF files allowed'}), 400

    # Save PDF
    pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}.pdf")
    file.save(pdf_path)

    # Extract text
    content_text = extract_text_from_pdf(pdf_path)
    # Use first few lines as title/abstract (simplified)
    lines = content_text.strip().split('\n')
    title = lines[0][:200] if lines else "Untitled"
    abstract = "\n".join(lines[1:5]) if len(lines) > 1 else ""

    # Generate embedding for the whole text
    embedding = embed_text(content_text[:5000])  # limit to first 5000 chars

    # Create paper record
    chroma_id = str(uuid.uuid4())
    paper = Paper(
        title=title,
        authors="",
        abstract=abstract,
        content_text=content_text,
        pdf_path=pdf_path,
        workspace_id=workspace_id,
        chroma_id=chroma_id
    )
    db.session.add(paper)
    db.session.commit()

    # Add to ChromaDB
    paper_collection.add(
        documents=[content_text[:5000]],
        metadatas=[{
            "paper_id": paper.id,
            "title": title,
            "workspace_id": workspace_id
        }],
        ids=[chroma_id],
        embeddings=[embedding]
    )

    log_provenance("Upload", "pdf_upload", {"filename": filename}, {"paper_id": paper.id}, user_id, workspace_id)

    return jsonify({"message": "Paper uploaded and indexed", "paper_id": paper.id}), 201

# ----------------------------------------------------------------------
# Semantic Search (using ChromaDB)
# ----------------------------------------------------------------------
@app.route('/api/search', methods=['GET'])
@jwt_required()
def semantic_search():
    query = request.args.get('q', '')
    if not query:
        return jsonify({'error': 'Query required'}), 400

    # Embed query
    query_emb = embed_text(query)

    # Search ChromaDB
    results = paper_collection.query(
        query_embeddings=[query_emb],
        n_results=10,
        include=["metadatas", "distances"]
    )

    papers = []
    if results['ids']:
        for i, chroma_id in enumerate(results['ids'][0]):
            metadata = results['metadatas'][0][i]
            # Retrieve paper from SQL
            paper = Paper.query.get(metadata['paper_id'])
            if paper:
                papers.append({
                    'id': paper.id,
                    'title': paper.title,
                    'abstract': paper.abstract[:300] + "...",
                    'score': 1 - results['distances'][0][i]  # cosine distance to similarity
                })

    log_provenance("Search", "semantic_search", {"query": query}, {"papers_found": len(papers)}, get_jwt_identity(), None)
    return jsonify({'papers': papers}), 200

# ----------------------------------------------------------------------
# Agentic Orchestration
# ----------------------------------------------------------------------
class Orchestrator:
    """Orchestrates multi‑agent research tasks."""

    def __init__(self, user_id, workspace_id):
        self.user_id = user_id
        self.workspace_id = workspace_id

    def run_literature_review(self, goal: str) -> Dict:
        # 1. Planning
        plan_prompt = f"Given the research goal: '{goal}', list the steps needed to conduct a literature review. Return as a numbered list."
        plan = call_groq("You are a research planning assistant.", plan_prompt, temperature=0.2)
        log_provenance("Orchestrator", "plan", {"goal": goal}, {"plan": plan}, self.user_id, self.workspace_id)

        # 2. Retrieval
        retrieval_agent = RetrievalAgent(self.user_id, self.workspace_id)
        papers = retrieval_agent.search(goal)

        # 3. Verification (bias check)
        verification_agent = VerificationAgent(self.user_id, self.workspace_id)
        verified_papers = verification_agent.verify(papers, goal)

        # 4. Governance (compliance check)
        governance_agent = GovernanceAgent(self.user_id, self.workspace_id)
        final_papers = governance_agent.filter(verified_papers)

        # 5. Synthesis
        synthesis_prompt = f"Based on the following papers, write a concise literature review summary addressing the goal: '{goal}'\n\nPapers:\n{json.dumps(final_papers, indent=2)}"
        summary = call_groq("You are an expert research synthesizer.", synthesis_prompt, temperature=0.3)

        result = {
            "goal": goal,
            "plan": plan,
            "papers_found": len(papers),
            "papers_verified": len(verified_papers),
            "papers_final": len(final_papers),
            "summary": summary
        }
        log_provenance("Orchestrator", "literature_review", {"goal": goal}, result, self.user_id, self.workspace_id)
        return result

class RetrievalAgent:
    """Performs semantic search across indexed papers."""

    def __init__(self, user_id, workspace_id):
        self.user_id = user_id
        self.workspace_id = workspace_id

    def search(self, query: str, top_k=10) -> List[Dict]:
        # Filter by workspace? We'll search all papers but include workspace_id in metadata.
        # For simplicity, we search the whole collection and then filter.
        query_emb = embed_text(query)
        results = paper_collection.query(
            query_embeddings=[query_emb],
            n_results=top_k * 2,
            include=["metadatas", "distances"]
        )
        papers = []
        if results['ids']:
            for i, chroma_id in enumerate(results['ids'][0]):
                metadata = results['metadatas'][0][i]
                # Optionally restrict to current workspace
                if metadata.get('workspace_id') != self.workspace_id:
                    continue
                paper = Paper.query.get(metadata['paper_id'])
                if paper:
                    papers.append({
                        'id': paper.id,
                        'title': paper.title,
                        'abstract': paper.abstract,
                        'content': paper.content_text[:1000],  # for verification
                        'score': 1 - results['distances'][0][i]
                    })
        papers = sorted(papers, key=lambda x: x['score'], reverse=True)[:top_k]
        log_provenance("RetrievalAgent", "search", {"query": query}, {"papers": papers}, self.user_id, self.workspace_id)
        return papers

class VerificationAgent:
    """Uses agent debate to detect bias and contradictions."""

    def __init__(self, user_id, workspace_id):
        self.user_id = user_id
        self.workspace_id = workspace_id

    def verify(self, papers: List[Dict], context: str) -> List[Dict]:
        verified = []
        for paper in papers:
            # Simulate two agents debating
            agent_a = call_groq(
                "You are a critical research analyst. Point out potential biases or limitations in the following paper abstract.",
                f"Abstract: {paper['abstract']}\nContext: {context}",
                temperature=0.4
            )
            agent_b = call_groq(
                "You are a supportive researcher. Defend the paper's contributions and note its strengths.",
                f"Abstract: {paper['abstract']}\nContext: {context}\n\nCritique from Agent A: {agent_a}",
                temperature=0.4
            )
            # Judge: combine and decide if paper passes
            judge = call_groq(
                "You are a meta‑reviewer. Based on the critique and defense, decide if this paper is reliable and relevant. Answer with YES or NO and a brief reason.",
                f"Critique: {agent_a}\nDefense: {agent_b}",
                temperature=0.2
            )
            if judge.strip().upper().startswith("YES"):
                paper['verification_notes'] = judge
                verified.append(paper)

        log_provenance("VerificationAgent", "verify", {"papers": papers, "context": context}, {"verified": verified}, self.user_id, self.workspace_id)
        return verified

class GovernanceAgent:
    """Checks for ethical and regulatory compliance."""

    def __init__(self, user_id, workspace_id):
        self.user_id = user_id
        self.workspace_id = workspace_id

    def filter(self, papers: List[Dict]) -> List[Dict]:
        filtered = []
        rules = [
            "Does this paper involve human subjects without ethical approval?",
            "Does it contain harmful content?",
            "Is it compliant with open science guidelines?"
        ]
        for paper in papers:
            content = paper.get('abstract', '') + "\n" + paper.get('content', '')
            # Simple keyword check + LLM verification
            prompt = f"Check the following paper content against these rules:\n" + "\n".join(rules) + f"\n\nPaper: {content[:1500]}\n\nRespond with PASS or FAIL and reason."
            result = call_groq("You are a compliance officer.", prompt, temperature=0.2)
            if "PASS" in result.upper():
                paper['governance_notes'] = result
                filtered.append(paper)

        log_provenance("GovernanceAgent", "filter", {"papers": papers}, {"filtered": filtered}, self.user_id, self.workspace_id)
        return filtered

# ----------------------------------------------------------------------
# API endpoint for agentic literature review
# ----------------------------------------------------------------------
@app.route('/api/literature_review', methods=['POST'])
@jwt_required()
def literature_review():
    user_id = get_jwt_identity()
    data = request.get_json()
    workspace_id = data.get('workspace_id')
    goal = data.get('goal')
    if not workspace_id or not goal:
        return jsonify({'error': 'workspace_id and goal required'}), 400

    workspace = Workspace.query.filter_by(id=workspace_id, user_id=user_id).first()
    if not workspace:
        return jsonify({'error': 'Workspace not found'}), 404

    orchestrator = Orchestrator(user_id, workspace_id)
    result = orchestrator.run_literature_review(goal)
    return jsonify(result), 200

# ----------------------------------------------------------------------
# Multilingual support (translate query or papers)
# ----------------------------------------------------------------------
@app.route('/api/translate', methods=['POST'])
@jwt_required()
def translate():
    data = request.get_json()
    text = data.get('text', '')
    target = data.get('target', 'en')
    if not text:
        return jsonify({'error': 'text required'}), 400
    translated = translate_text(text, target)
    return jsonify({'original': text, 'translated': translated, 'target': target}), 200

# ----------------------------------------------------------------------
# IRB / Grant Copilot (template + LLM)
# ----------------------------------------------------------------------
@app.route('/api/irb_draft', methods=['POST'])
@jwt_required()
def irb_draft():
    data = request.get_json()
    study_description = data.get('description', '')
    if not study_description:
        return jsonify({'error': 'Study description required'}), 400

    template = """
    IRB Protocol Draft
    -------------------
    Study Title: [Auto-generated]
    Principal Investigator: [User]
    Objectives: {description}
    Methodology: (to be filled)
    Risk Assessment: (to be filled)
    Informed Consent: (to be attached)
    """
    prompt = f"Based on the following study description, generate a draft IRB protocol with appropriate sections:\n\n{study_description}"
    draft = call_groq("You are an IRB expert.", prompt, temperature=0.3)
    log_provenance("IRB", "draft", {"description": study_description}, {"draft": draft}, get_jwt_identity(), None)
    return jsonify({'draft': draft}), 200

@app.route('/api/grant_draft', methods=['POST'])
@jwt_required()
def grant_draft():
    data = request.get_json()
    topic = data.get('topic', '')
    agency = data.get('agency', 'NSF')
    if not topic:
        return jsonify({'error': 'Topic required'}), 400

    prompt = f"Draft a grant proposal for {agency} on the topic: '{topic}'. Include sections: Summary, Introduction, Methods, Expected Outcomes, Budget Justification."
    draft = call_groq("You are a grant writing assistant.", prompt, temperature=0.3)
    log_provenance("Grant", "draft", {"topic": topic, "agency": agency}, {"draft": draft}, get_jwt_identity(), None)
    return jsonify({'draft': draft}), 200

# ----------------------------------------------------------------------
# Chat endpoint (simple, but uses papers context)
# ----------------------------------------------------------------------
@app.route('/api/chat', methods=['POST'])
@jwt_required()
def chat():
    user_id = get_jwt_identity()
    data = request.get_json()
    workspace_id = data.get('workspace_id')
    message = data.get('message')
    if not workspace_id or not message:
        return jsonify({'error': 'workspace_id and message required'}), 400

    workspace = Workspace.query.filter_by(id=workspace_id, user_id=user_id).first()
    if not workspace:
        return jsonify({'error': 'Workspace not found'}), 404

    # Retrieve relevant papers using semantic search
    query_emb = embed_text(message)
    results = paper_collection.query(
        query_embeddings=[query_emb],
        n_results=5,
        include=["metadatas"]
    )
    context_papers = []
    if results['ids']:
        for i, chroma_id in enumerate(results['ids'][0]):
            metadata = results['metadatas'][0][i]
            paper = Paper.query.get(metadata['paper_id'])
            if paper and paper.workspace_id == workspace_id:
                context_papers.append(f"Title: {paper.title}\nAbstract: {paper.abstract}")

    context_str = "\n\n".join(context_papers) if context_papers else "No relevant papers found in this workspace."

    system_prompt = f"You are a research assistant. Use the following papers to answer the user's question:\n\n{context_str}"
    response = call_groq(system_prompt, message, temperature=0.3)

    # Store conversation
    conv = Conversation(workspace_id=workspace_id, user_message=message, bot_response=response)
    db.session.add(conv)
    db.session.commit()

    return jsonify({'response': response}), 200

# ----------------------------------------------------------------------
# Provenance log retrieval (optional)
# ----------------------------------------------------------------------
@app.route('/api/provenance', methods=['GET'])
@jwt_required()
def get_provenance():
    user_id = get_jwt_identity()
    logs = ProvenanceLog.query.filter_by(user_id=user_id).order_by(ProvenanceLog.timestamp.desc()).limit(50).all()
    return jsonify([{
        'agent': l.agent_name,
        'action': l.action,
        'input': json.loads(l.input_data),
        'output': json.loads(l.output_data),
        'timestamp': l.timestamp.isoformat()
    } for l in logs]), 200

# ----------------------------------------------------------------------
# Health check
# ----------------------------------------------------------------------
@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'ResearchHub AI (Free Edition)'}), 200

# ----------------------------------------------------------------------
# Run the app
# ----------------------------------------------------------------------
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)