"""
ResearchHub AI - Comprehensive Flask Backend
An intelligent research paper management system with agentic AI capabilities
Built with Flask, JWT authentication, Groq API integration, and vector search
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import jwt
import os
import json
import sqlite3
from datetime import datetime, timedelta
import requests
from typing import List, Dict, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
import io
import PyPDF2

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['GROQ_API_KEY'] = os.getenv('GROQ_API_KEY', '')
app.config['DATABASE'] = 'researchhub.db'

# Enable CORS
CORS(app, resources={r"/*": {"origins": "*"}})

# Initialize sentence transformer for vector embeddings
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# ======================= DATABASE SETUP =======================

def get_db():
    """Get database connection"""
    db = sqlite3.connect(app.config['DATABASE'])
    db.row_factory = sqlite3.Row
    return db

def init_db():
    """Initialize database with required tables"""
    db = get_db()
    cursor = db.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Workspaces table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS workspaces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Papers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS papers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            workspace_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            authors TEXT,
            abstract TEXT,
            publication_date TEXT,
            source TEXT,
            pdf_url TEXT,
            pdf_content TEXT,
            metadata TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (workspace_id) REFERENCES workspaces (id)
        )
    ''')
    
    # Paper embeddings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS paper_embeddings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paper_id INTEGER NOT NULL,
            embedding BLOB NOT NULL,
            FOREIGN KEY (paper_id) REFERENCES papers (id)
        )
    ''')
    
    # Conversations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            workspace_id INTEGER NOT NULL,
            user_message TEXT NOT NULL,
            ai_response TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (workspace_id) REFERENCES workspaces (id)
        )
    ''')
    
    # Analysis results table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            workspace_id INTEGER NOT NULL,
            analysis_type TEXT NOT NULL,
            paper_ids TEXT,
            result TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (workspace_id) REFERENCES workspaces (id)
        )
    ''')
    
    db.commit()
    db.close()

# Initialize database on startup
init_db()

# ======================= AUTHENTICATION =======================

def token_required(f):
    """Decorator to protect routes with JWT authentication"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token from header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({'message': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user_id = data['user_id']
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Invalid token'}), 401
        
        return f(current_user_id, *args, **kwargs)
    
    return decorated

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Email and password are required'}), 400
    
    email = data['email']
    password = data['password']
    name = data.get('name', '')
    
    db = get_db()
    cursor = db.cursor()
    
    # Check if user exists
    cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
    if cursor.fetchone():
        db.close()
        return jsonify({'message': 'User already exists'}), 400
    
    # Create user
    password_hash = generate_password_hash(password)
    cursor.execute(
        'INSERT INTO users (email, password_hash, name) VALUES (?, ?, ?)',
        (email, password_hash, name)
    )
    db.commit()
    user_id = cursor.lastrowid
    
    # Create default workspace
    cursor.execute(
        'INSERT INTO workspaces (user_id, name, description) VALUES (?, ?, ?)',
        (user_id, 'My Research', 'Default workspace')
    )
    db.commit()
    db.close()
    
    return jsonify({
        'message': 'User registered successfully',
        'user_id': user_id
    }), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user and return JWT token"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Email and password are required'}), 400
    
    email = data['email']
    password = data['password']
    
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('SELECT id, password_hash, name FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    db.close()
    
    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({'message': 'Invalid credentials'}), 401
    
    # Generate JWT token
    token = jwt.encode({
        'user_id': user['id'],
        'exp': datetime.utcnow() + timedelta(days=7)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({
        'token': token,
        'user': {
            'id': user['id'],
            'email': email,
            'name': user['name']
        }
    }), 200

# ======================= WORKSPACES =======================

@app.route('/api/workspaces', methods=['GET'])
@token_required
def get_workspaces(current_user_id):
    """Get all workspaces for the current user"""
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('''
        SELECT w.id, w.name, w.description, w.created_at,
               COUNT(DISTINCT p.id) as paper_count
        FROM workspaces w
        LEFT JOIN papers p ON w.id = p.workspace_id
        WHERE w.user_id = ?
        GROUP BY w.id
        ORDER BY w.created_at DESC
    ''', (current_user_id,))
    
    workspaces = [dict(row) for row in cursor.fetchall()]
    db.close()
    
    return jsonify({'workspaces': workspaces}), 200

@app.route('/api/workspaces', methods=['POST'])
@token_required
def create_workspace(current_user_id):
    """Create a new workspace"""
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'message': 'Workspace name is required'}), 400
    
    name = data['name']
    description = data.get('description', '')
    
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute(
        'INSERT INTO workspaces (user_id, name, description) VALUES (?, ?, ?)',
        (current_user_id, name, description)
    )
    db.commit()
    workspace_id = cursor.lastrowid
    db.close()
    
    return jsonify({
        'message': 'Workspace created successfully',
        'workspace_id': workspace_id
    }), 201

@app.route('/api/workspaces/<int:workspace_id>', methods=['DELETE'])
@token_required
def delete_workspace(current_user_id, workspace_id):
    """Delete a workspace"""
    db = get_db()
    cursor = db.cursor()
    
    # Verify ownership
    cursor.execute('SELECT user_id FROM workspaces WHERE id = ?', (workspace_id,))
    workspace = cursor.fetchone()
    
    if not workspace or workspace['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Workspace not found'}), 404
    
    # Delete workspace and related data
    cursor.execute('DELETE FROM conversations WHERE workspace_id = ?', (workspace_id,))
    cursor.execute('DELETE FROM analysis_results WHERE workspace_id = ?', (workspace_id,))
    
    # Delete papers and embeddings
    cursor.execute('SELECT id FROM papers WHERE workspace_id = ?', (workspace_id,))
    paper_ids = [row['id'] for row in cursor.fetchall()]
    
    for paper_id in paper_ids:
        cursor.execute('DELETE FROM paper_embeddings WHERE paper_id = ?', (paper_id,))
    
    cursor.execute('DELETE FROM papers WHERE workspace_id = ?', (workspace_id,))
    cursor.execute('DELETE FROM workspaces WHERE id = ?', (workspace_id,))
    
    db.commit()
    db.close()
    
    return jsonify({'message': 'Workspace deleted successfully'}), 200

# ======================= PAPER SEARCH =======================

@app.route('/api/papers/search', methods=['GET'])
@token_required
def search_papers(current_user_id):
    """Search for papers from academic databases"""
    query = request.args.get('query', '')
    max_results = int(request.args.get('max_results', 10))
    
    if not query:
        return jsonify({'message': 'Query parameter is required'}), 400
    
    # For demo purposes, returning mock data
    # In production, integrate with arXiv, PubMed, Semantic Scholar APIs
    papers = search_arxiv(query, max_results)
    
    return jsonify({'papers': papers, 'count': len(papers)}), 200

def search_arxiv(query: str, max_results: int = 10) -> List[Dict]:
    """Search arXiv for papers"""
    try:
        base_url = 'http://export.arxiv.org/api/query'
        params = {
            'search_query': f'all:{query}',
            'start': 0,
            'max_results': max_results
        }
        
        response = requests.get(base_url, params=params, timeout=10)
        
        if response.status_code != 200:
            return []
        
        # Parse XML response (simplified)
        import xml.etree.ElementTree as ET
        root = ET.fromstring(response.content)
        
        papers = []
        namespace = {'atom': 'http://www.w3.org/2005/Atom'}
        
        for entry in root.findall('atom:entry', namespace):
            title = entry.find('atom:title', namespace)
            summary = entry.find('atom:summary', namespace)
            published = entry.find('atom:published', namespace)
            
            authors = []
            for author in entry.findall('atom:author', namespace):
                name = author.find('atom:name', namespace)
                if name is not None:
                    authors.append(name.text)
            
            paper = {
                'title': title.text.strip() if title is not None else '',
                'abstract': summary.text.strip() if summary is not None else '',
                'authors': authors,
                'publication_date': published.text[:10] if published is not None else '',
                'source': 'arXiv'
            }
            papers.append(paper)
        
        return papers
    except Exception as e:
        print(f"Error searching arXiv: {e}")
        return []

# ======================= PAPER MANAGEMENT =======================

@app.route('/api/workspaces/<int:workspace_id>/papers', methods=['GET'])
@token_required
def get_workspace_papers(current_user_id, workspace_id):
    """Get all papers in a workspace"""
    db = get_db()
    cursor = db.cursor()
    
    # Verify workspace ownership
    cursor.execute('SELECT user_id FROM workspaces WHERE id = ?', (workspace_id,))
    workspace = cursor.fetchone()
    
    if not workspace or workspace['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Workspace not found'}), 404
    
    cursor.execute('''
        SELECT id, title, authors, abstract, publication_date, source, created_at
        FROM papers
        WHERE workspace_id = ?
        ORDER BY created_at DESC
    ''', (workspace_id,))
    
    papers = [dict(row) for row in cursor.fetchall()]
    db.close()
    
    return jsonify({'papers': papers}), 200

@app.route('/api/workspaces/<int:workspace_id>/papers', methods=['POST'])
@token_required
def import_paper(current_user_id, workspace_id):
    """Import a paper into a workspace"""
    data = request.get_json()
    
    if not data or not data.get('title'):
        return jsonify({'message': 'Paper title is required'}), 400
    
    db = get_db()
    cursor = db.cursor()
    
    # Verify workspace ownership
    cursor.execute('SELECT user_id FROM workspaces WHERE id = ?', (workspace_id,))
    workspace = cursor.fetchone()
    
    if not workspace or workspace['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Workspace not found'}), 404
    
    # Insert paper
    title = data['title']
    authors = json.dumps(data.get('authors', []))
    abstract = data.get('abstract', '')
    publication_date = data.get('publication_date', '')
    source = data.get('source', 'Manual')
    metadata = json.dumps(data.get('metadata', {}))
    
    cursor.execute('''
        INSERT INTO papers (workspace_id, title, authors, abstract, publication_date, source, metadata)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (workspace_id, title, authors, abstract, publication_date, source, metadata))
    
    db.commit()
    paper_id = cursor.lastrowid
    
    # Generate and store embeddings
    text_for_embedding = f"{title} {abstract}"
    embedding = embedding_model.encode(text_for_embedding)
    embedding_bytes = embedding.tobytes()
    
    cursor.execute(
        'INSERT INTO paper_embeddings (paper_id, embedding) VALUES (?, ?)',
        (paper_id, embedding_bytes)
    )
    db.commit()
    db.close()
    
    return jsonify({
        'message': 'Paper imported successfully',
        'paper_id': paper_id
    }), 201

@app.route('/api/papers/<int:paper_id>', methods=['DELETE'])
@token_required
def delete_paper(current_user_id, paper_id):
    """Delete a paper"""
    db = get_db()
    cursor = db.cursor()
    
    # Verify ownership through workspace
    cursor.execute('''
        SELECT w.user_id
        FROM papers p
        JOIN workspaces w ON p.workspace_id = w.id
        WHERE p.id = ?
    ''', (paper_id,))
    
    result = cursor.fetchone()
    
    if not result or result['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Paper not found'}), 404
    
    # Delete paper and embeddings
    cursor.execute('DELETE FROM paper_embeddings WHERE paper_id = ?', (paper_id,))
    cursor.execute('DELETE FROM papers WHERE id = ?', (paper_id,))
    db.commit()
    db.close()
    
    return jsonify({'message': 'Paper deleted successfully'}), 200

@app.route('/api/papers/upload', methods=['POST'])
@token_required
def upload_pdf(current_user_id):
    """Upload a PDF paper"""
    if 'file' not in request.files:
        return jsonify({'message': 'No file provided'}), 400
    
    file = request.files['file']
    workspace_id = request.form.get('workspace_id')
    
    if not workspace_id:
        return jsonify({'message': 'Workspace ID is required'}), 400
    
    workspace_id = int(workspace_id)
    
    db = get_db()
    cursor = db.cursor()
    
    # Verify workspace ownership
    cursor.execute('SELECT user_id FROM workspaces WHERE id = ?', (workspace_id,))
    workspace = cursor.fetchone()
    
    if not workspace or workspace['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Workspace not found'}), 404
    
    # Extract text from PDF
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file.read()))
        full_text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                full_text += page_text + "\n"
        
        if not full_text.strip():
            return jsonify({'message': 'Could not extract text from PDF'}), 400
        
        # Simple extraction of title (first non-empty line)
        lines = [line.strip() for line in full_text.split('\n') if line.strip()]
        title = lines[0][:200] if lines else file.filename
        
        # Extract abstract (look for abstract section)
        abstract = extract_abstract_from_text(full_text)
        
        # Insert paper with full content
        cursor.execute('''
            INSERT INTO papers (workspace_id, title, abstract, pdf_content, source, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (workspace_id, title, abstract, full_text, 'Upload', json.dumps({'filename': file.filename})))
        
        db.commit()
        paper_id = cursor.lastrowid
        
        # Generate embeddings from full text (first 2000 chars for better context)
        text_for_embedding = f"{title} {abstract} {full_text[:2000]}"
        embedding = embedding_model.encode(text_for_embedding)
        embedding_bytes = embedding.tobytes()
        
        cursor.execute(
            'INSERT INTO paper_embeddings (paper_id, embedding) VALUES (?, ?)',
            (paper_id, embedding_bytes)
        )
        db.commit()
        db.close()
        
        return jsonify({
            'message': 'PDF uploaded successfully',
            'paper_id': paper_id,
            'title': title
        }), 201
        
    except Exception as e:
        db.close()
        return jsonify({'message': f'Error processing PDF: {str(e)}'}), 500

def extract_abstract_from_text(text):
    """Helper function to extract abstract from PDF text"""
    text_lower = text.lower()
    print(text_lower)
    
    # Look for abstract section
    abstract_patterns = [
        'abstract',
        'abstract:',
        'abstract -',
        'summary',
        'overview'
    ]
    
    for pattern in abstract_patterns:
        if pattern in text_lower:
            # Find the position of abstract
            pos = text_lower.find(pattern)
            # Get the next 500-1000 characters as abstract
            abstract = text[pos:pos + 1000].split('\n\n')[0]
            # Clean up
            abstract = abstract.replace('Abstract', '').replace('ABSTRACT', '').strip(' :-\n')
            return abstract[:500]  # Limit abstract length
    
    # If no abstract found, return first 500 chars
    return text[:500]

# ======================= AI CHATBOT =======================

def call_groq_api(messages: List[Dict], temperature: float = 0.3) -> str:
    """Call Groq API for chat completion"""
    api_key = app.config['GROQ_API_KEY']
    
    if not api_key:
        return "Error: Groq API key not configured"
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    data = {
        'model': 'llama-3.3-70b-versatile',
        'messages': messages,
        'temperature': temperature,
        'max_tokens': 2000,
        'top_p': 0.9
    }
    
    try:
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            return f"Error: API returned status {response.status_code}"
            
    except Exception as e:
        return f"Error calling Groq API: {str(e)}"

def create_research_context(papers: List[Dict], query: str) -> str:
    """Create research context from papers"""
    context_parts = []
    
    for paper in papers:
        authors = json.loads(paper['authors']) if paper['authors'] else []
        author_str = ', '.join(authors) if authors else 'Unknown'
        
        paper_context = f"""
Title: {paper['title']}
Authors: {author_str}
Abstract: {paper['abstract'] or 'No abstract available'}
---"""
        context_parts.append(paper_context)
    
    full_context = '\n'.join(context_parts)
    return f"Research Papers Context:\n{full_context}\n\nUser Query: {query}"

@app.route('/api/workspaces/<int:workspace_id>/chat', methods=['POST'])
@token_required
def chat_with_papers(current_user_id, workspace_id):
    """Chat with AI about papers in workspace"""
    data = request.get_json()
    
    if not data or not data.get('message'):
        return jsonify({'message': 'Message is required'}), 400
    
    user_message = data['message']
    
    db = get_db()
    cursor = db.cursor()
    
    # Verify workspace ownership
    cursor.execute('SELECT user_id FROM workspaces WHERE id = ?', (workspace_id,))
    workspace = cursor.fetchone()
    
    if not workspace or workspace['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Workspace not found'}), 404
    
    # Get workspace papers
    cursor.execute('''
        SELECT id, title, authors, abstract
        FROM papers
        WHERE workspace_id = ?
        ORDER BY created_at DESC
        LIMIT 10
    ''', (workspace_id,))
    
    papers = [dict(row) for row in cursor.fetchall()]
    
    # Get recent conversation history
    cursor.execute('''
        SELECT user_message, ai_response
        FROM conversations
        WHERE workspace_id = ?
        ORDER BY created_at DESC
        LIMIT 5
    ''', (workspace_id,))
    
    history = cursor.fetchall()
    
    # Build messages for Groq API
    messages = [
        {
            "role": "system",
            "content": f"You are a research assistant. You have access to the following research papers: {create_research_context(papers, user_message)}"
        }
    ]
    
    # Add conversation history
    for conv in reversed(history):
        messages.append({"role": "user", "content": conv['user_message']})
        messages.append({"role": "assistant", "content": conv['ai_response']})
    
    # Add current message
    messages.append({"role": "user", "content": user_message})
    
    # Get AI response
    ai_response = call_groq_api(messages)
    
    # Store conversation
    cursor.execute('''
        INSERT INTO conversations (workspace_id, user_message, ai_response)
        VALUES (?, ?, ?)
    ''', (workspace_id, user_message, ai_response))
    
    db.commit()
    db.close()
    
    return jsonify({
        'response': ai_response,
        'paper_count': len(papers)
    }), 200

@app.route('/api/workspaces/<int:workspace_id>/conversations', methods=['GET'])
@token_required
def get_conversations(current_user_id, workspace_id):
    """Get conversation history for a workspace"""
    db = get_db()
    cursor = db.cursor()
    
    # Verify workspace ownership
    cursor.execute('SELECT user_id FROM workspaces WHERE id = ?', (workspace_id,))
    workspace = cursor.fetchone()
    
    if not workspace or workspace['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Workspace not found'}), 404
    
    cursor.execute('''
        SELECT id, user_message, ai_response, created_at
        FROM conversations
        WHERE workspace_id = ?
        ORDER BY created_at DESC
        LIMIT 50
    ''', (workspace_id,))
    
    conversations = [dict(row) for row in cursor.fetchall()]
    db.close()
    
    return jsonify({'conversations': conversations}), 200

# ======================= AI ANALYSIS TOOLS =======================

@app.route('/api/analysis/summarize', methods=['POST'])
@token_required
def generate_summaries(current_user_id):
    """Generate summaries for selected papers"""
    data = request.get_json()
    
    if not data or not data.get('paper_ids'):
        return jsonify({'message': 'Paper IDs are required'}), 400
    
    paper_ids = data['paper_ids']
    workspace_id = data.get('workspace_id')
    
    db = get_db()
    cursor = db.cursor()
    
    # Get papers
    placeholders = ','.join('?' * len(paper_ids))
    cursor.execute(f'''
        SELECT p.id, p.title, p.authors, p.abstract, w.user_id
        FROM papers p
        JOIN workspaces w ON p.workspace_id = w.id
        WHERE p.id IN ({placeholders})
    ''', paper_ids)
    
    papers = [dict(row) for row in cursor.fetchall()]
    
    if not papers or papers[0]['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Papers not found'}), 404
    
    # Generate summaries
    summaries = []
    for paper in papers:
        prompt = f"""Generate a concise summary of this research paper:

Title: {paper['title']}
Abstract: {paper['abstract']}

Provide a 3-4 sentence summary highlighting the main findings and contributions."""
        
        messages = [
            {"role": "system", "content": "You are a research assistant that creates concise paper summaries."},
            {"role": "user", "content": prompt}
        ]
        
        summary = call_groq_api(messages)
        summaries.append({
            'paper_id': paper['id'],
            'title': paper['title'],
            'summary': summary
        })
    
    # Store analysis result
    if workspace_id:
        result_json = json.dumps(summaries)
        cursor.execute('''
            INSERT INTO analysis_results (workspace_id, analysis_type, paper_ids, result)
            VALUES (?, ?, ?, ?)
        ''', (workspace_id, 'summaries', json.dumps(paper_ids), result_json))
        db.commit()
    
    db.close()
    
    return jsonify({'summaries': summaries}), 200

@app.route('/api/analysis/insights', methods=['POST'])
@token_required
def extract_insights(current_user_id):
    """Extract key insights from selected papers"""
    data = request.get_json()
    
    if not data or not data.get('paper_ids'):
        return jsonify({'message': 'Paper IDs are required'}), 400
    
    paper_ids = data['paper_ids']
    workspace_id = data.get('workspace_id')
    
    db = get_db()
    cursor = db.cursor()
    
    # Get papers
    placeholders = ','.join('?' * len(paper_ids))
    cursor.execute(f'''
        SELECT p.id, p.title, p.abstract, w.user_id
        FROM papers p
        JOIN workspaces w ON p.workspace_id = w.id
        WHERE p.id IN ({placeholders})
    ''', paper_ids)
    
    papers = [dict(row) for row in cursor.fetchall()]
    
    if not papers or papers[0]['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Papers not found'}), 404
    
    # Combine papers context
    papers_text = "\n\n".join([
        f"Paper {i+1}: {p['title']}\nAbstract: {p['abstract']}"
        for i, p in enumerate(papers)
    ])
    
    prompt = f"""Analyze these research papers and extract key insights and trends:

{papers_text}

Provide:
1. Main themes and trends
2. Key methodologies used
3. Important findings
4. Research gaps identified"""
    
    messages = [
        {"role": "system", "content": "You are an expert research analyst."},
        {"role": "user", "content": prompt}
    ]
    
    insights = call_groq_api(messages, temperature=0.5)
    
    # Store analysis result
    if workspace_id:
        cursor.execute('''
            INSERT INTO analysis_results (workspace_id, analysis_type, paper_ids, result)
            VALUES (?, ?, ?, ?)
        ''', (workspace_id, 'insights', json.dumps(paper_ids), insights))
        db.commit()
    
    db.close()
    
    return jsonify({'insights': insights}), 200

@app.route('/api/analysis/review', methods=['POST'])
@token_required
def generate_literature_review(current_user_id):
    """Generate a comprehensive literature review"""
    data = request.get_json()
    
    if not data or not data.get('paper_ids'):
        return jsonify({'message': 'Paper IDs are required'}), 400
    
    paper_ids = data['paper_ids']
    workspace_id = data.get('workspace_id')
    
    db = get_db()
    cursor = db.cursor()
    
    # Get papers
    placeholders = ','.join('?' * len(paper_ids))
    cursor.execute(f'''
        SELECT p.id, p.title, p.authors, p.abstract, p.publication_date, w.user_id
        FROM papers p
        JOIN workspaces w ON p.workspace_id = w.id
        WHERE p.id IN ({placeholders})
    ''', paper_ids)
    
    papers = [dict(row) for row in cursor.fetchall()]
    
    if not papers or papers[0]['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Papers not found'}), 404
    
    # Create comprehensive context
    papers_context = []
    for paper in papers:
        authors = json.loads(paper['authors']) if paper['authors'] else []
        author_str = ', '.join(authors) if authors else 'Unknown'
        
        papers_context.append(f"""
Title: {paper['title']}
Authors: {author_str}
Year: {paper['publication_date'][:4] if paper['publication_date'] else 'N/A'}
Abstract: {paper['abstract'] or 'No abstract available'}
""")
    
    combined_context = "\n---\n".join(papers_context)
    
    prompt = f"""Write a comprehensive literature review based on these research papers:

{combined_context}

Structure the review with:
1. Overview - Introduce the research area
2. Key Findings - Synthesize main contributions across papers
3. Methodologies - Compare approaches used
4. Research Gaps - Identify areas for future work
5. Conclusions - Summarize the state of the field

Write in an academic style with proper flow between sections."""
    
    messages = [
        {"role": "system", "content": "You are an academic researcher writing a literature review."},
        {"role": "user", "content": prompt}
    ]
    
    review = call_groq_api(messages, temperature=0.4)
    
    # Store analysis result
    if workspace_id:
        cursor.execute('''
            INSERT INTO analysis_results (workspace_id, analysis_type, paper_ids, result)
            VALUES (?, ?, ?, ?)
        ''', (workspace_id, 'review', json.dumps(paper_ids), review))
        db.commit()
    
    db.close()
    
    return jsonify({'review': review}), 200

# ======================= SEMANTIC SEARCH =======================

@app.route('/api/workspaces/<int:workspace_id>/semantic-search', methods=['POST'])
@token_required
def semantic_search(current_user_id, workspace_id):
    """Perform semantic search within workspace papers"""
    data = request.get_json()
    
    if not data or not data.get('query'):
        return jsonify({'message': 'Query is required'}), 400
    
    query = data['query']
    top_k = data.get('top_k', 5)
    
    db = get_db()
    cursor = db.cursor()
    
    # Verify workspace ownership
    cursor.execute('SELECT user_id FROM workspaces WHERE id = ?', (workspace_id,))
    workspace = cursor.fetchone()
    
    if not workspace or workspace['user_id'] != current_user_id:
        db.close()
        return jsonify({'message': 'Workspace not found'}), 404
    
    # Get all papers with embeddings
    cursor.execute('''
        SELECT p.id, p.title, p.abstract, pe.embedding
        FROM papers p
        JOIN paper_embeddings pe ON p.id = pe.paper_id
        WHERE p.workspace_id = ?
    ''', (workspace_id,))
    
    papers_with_embeddings = cursor.fetchall()
    db.close()
    
    if not papers_with_embeddings:
        return jsonify({'results': []}), 200
    
    # Generate query embedding
    query_embedding = embedding_model.encode(query)
    
    # Calculate similarities
    similarities = []
    for paper in papers_with_embeddings:
        paper_embedding = np.frombuffer(paper['embedding'], dtype=np.float32)
        similarity = np.dot(query_embedding, paper_embedding) / (
            np.linalg.norm(query_embedding) * np.linalg.norm(paper_embedding)
        )
        similarities.append({
            'paper_id': paper['id'],
            'title': paper['title'],
            'abstract': paper['abstract'],
            'similarity': float(similarity)
        })
    
    # Sort by similarity and return top k
    similarities.sort(key=lambda x: x['similarity'], reverse=True)
    results = similarities[:top_k]
    
    return jsonify({'results': results}), 200

# ======================= HEALTH CHECK =======================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0'
    }), 200

@app.route('/', methods=['GET'])
def root():
    """Root endpoint"""
    return jsonify({
        'message': 'ResearchHub AI API',
        'version': '1.0.0',
        'endpoints': {
            'auth': '/api/auth/login, /api/auth/register',
            'workspaces': '/api/workspaces',
            'papers': '/api/papers',
            'chat': '/api/workspaces/{id}/chat',
            'analysis': '/api/analysis/summarize, /api/analysis/insights, /api/analysis/review'
        }
    }), 200

# ======================= ERROR HANDLERS =======================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'message': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'message': 'Internal server error'}), 500

# ======================= RUN APPLICATION =======================

if __name__ == '__main__':
    print("=" * 60)
    print("ResearchHub AI Backend")
    print("=" * 60)
    print(f"Database: {app.config['DATABASE']}")
    print(f"Groq API Key: {'✓ Configured' if app.config['GROQ_API_KEY'] else '✗ Not configured'}")
    print("=" * 60)
    print("\nStarting server on http://0.0.0.0:8000")
    print("Press CTRL+C to quit\n")
    
    app.run(host='0.0.0.0', port=8000, debug=True)
