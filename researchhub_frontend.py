"""
ResearchHub AI - Flask Frontend with Templates
Serves HTML pages with embedded CSS and JavaScript
Separate from the API backend
"""

from flask import Flask, render_template_string, session, redirect, url_for, request
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')

# Backend API URL (where the API backend runs)
BACKEND_API_URL = os.getenv('BACKEND_API_URL', 'http://localhost:8000')

# ======================= AUTH DECORATOR =======================

def login_required(f):
    """Decorator to protect routes that require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'token' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ======================= ROUTES =======================

@app.route('/')
def index():
    """Landing page"""
    if 'token' in session:
        return redirect(url_for('dashboard'))
    return render_template_string(INDEX_TEMPLATE)

@app.route('/login')
def login():
    """Login page"""
    print("in sess login")
    if 'token' in session:
        return redirect(url_for('dashboard'))
    
    return render_template_string(LOGIN_TEMPLATE, api_url=BACKEND_API_URL)

@app.route('/register')
def register():
    """Registration page"""
    if 'token' in session:
        
        return redirect(url_for('dashboard'))
    return render_template_string(REGISTER_TEMPLATE, api_url=BACKEND_API_URL)

@app.route('/dashboard')
def dashboard():
    """Main dashboard"""
    print("in sess login2")
    return render_template_string(DASHBOARD_TEMPLATE, api_url=BACKEND_API_URL)

@app.route('/search')

def search():
    """Search papers page"""
    return render_template_string(SEARCH_TEMPLATE, api_url=BACKEND_API_URL)

# Add these new routes

@app.route('/paper-writer')
def paper_writer():
    """Paper writer page with templates"""
    return render_template_string(PAPER_WRITER_TEMPLATE, api_url=BACKEND_API_URL)

@app.route('/paper-editor/<int:workspace_id>')

def paper_editor(workspace_id):
    """Paper editor canvas"""
    paper_id = request.args.get('paper_id')
    return render_template_string(
        PAPER_EDITOR_TEMPLATE, 
        api_url=BACKEND_API_URL, 
        workspace_id=workspace_id,
        paper_id=paper_id
    )

@app.route('/paper-editor/<int:workspace_id>/<int:paper_id>')

def edit_existing_paper(workspace_id, paper_id):
    """Edit existing paper"""
    return render_template_string(
        PAPER_EDITOR_TEMPLATE, 
        api_url=BACKEND_API_URL, 
        workspace_id=workspace_id,
        paper_id=paper_id
    )

@app.route('/paper-improver')

def paper_improver():
    """Paper improvement page"""
    return render_template_string(PAPER_IMPROVER_TEMPLATE, api_url=BACKEND_API_URL)

@app.route('/workspace/<int:workspace_id>')

def workspace(workspace_id):
    """Workspace detail page"""
    return render_template_string(WORKSPACE_TEMPLATE, api_url=BACKEND_API_URL, workspace_id=workspace_id)

@app.route('/ai-tools')

def ai_tools():
    """AI analysis tools page"""
    return render_template_string(AI_TOOLS_TEMPLATE, api_url=BACKEND_API_URL)

@app.route('/upload')

def upload():
    """PDF upload page"""
    return render_template_string(UPLOAD_TEMPLATE, api_url=BACKEND_API_URL)

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('index'))

# ======================= HTML TEMPLATES =======================
PAPER_EDITOR_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Paper Editor - ResearchHub AI</title>
    <!-- Include Quill.js for rich text editing -->
    <link href="https://cdnjs.cloudflare.com/ajax/libs/quill/1.3.6/quill.snow.css" rel="stylesheet">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/quill/1.3.6/quill.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }

        .navbar {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .navbar h1 {
            font-size: 1.5rem;
        }

        .navbar-links {
            display: flex;
            gap: 20px;
        }

        .navbar-links a {
            color: white;
            text-decoration: none;
            padding: 8px 15px;
            border-radius: 5px;
            transition: background 0.3s;
        }

        .navbar-links a:hover {
            background: rgba(255,255,255,0.2);
        }

        .editor-container {
            flex: 1;
            display: flex;
            padding: 20px;
            gap: 20px;
            overflow: hidden;
            min-height: 0;
            height: calc(100vh - 80px);
        }

        .editor-main {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: white;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
            min-height: 0;
            height: 100%;
        }

        .editor-toolbar {
            padding: 15px;
            background: #f9f9f9;
            border-bottom: 1px solid #e0e0e0;
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }

        .editor-toolbar button {
            padding: 8px 15px;
            background: white;
            border: 1px solid #ddd;
            border-radius: 5px;
            cursor: pointer;
            font-size: 0.9rem;
        }

        .editor-toolbar button:hover {
            background: #f0f0f0;
        }

        .editor-toolbar button.primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
        }

        .editor-toolbar button.primary:hover {
            opacity: 0.9;
        }

        .editor-title {
            padding: 15px;
            border-bottom: 1px solid #e0e0e0;
        }

        .editor-title input {
            width: 100%;
            padding: 10px;
            font-size: 1.5rem;
            border: 2px solid #e0e0e0;
            border-radius: 5px;
            font-weight: bold;
        }

        .editor-title input:focus {
            outline: none;
            border-color: #667eea;
        }

        #editor {
            flex: 1;
            overflow-y: auto;
            padding: 0;
            background: white;
            min-height: 0;
            height: 100%;
            position: relative;
        }

        /* Quill specific styles */
        .ql-container {
            font-size: 16px;
            font-family: inherit;
            height: calc(100% - 42px) !important;
            min-height: 400px !important;
            border: none !important;
        }

        .ql-toolbar {
            border-top-left-radius: 0;
            border-top-right-radius: 0;
            background: #f9f9f9;
            border: none !important;
            border-bottom: 1px solid #e0e0e0 !important;
        }

        .ql-editor {
            min-height: 400px;
            padding: 20px;
            font-size: 16px;
            line-height: 1.6;
        }

        .sidebar {
            width: 300px;
            background: white;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 20px;
            overflow-y: auto;
        }

        .sidebar-section {
            margin-bottom: 30px;
        }

        .sidebar-section h3 {
            color: #667eea;
            margin-bottom: 15px;
            padding-bottom: 5px;
            border-bottom: 2px solid #f0f0f0;
        }

        .ai-suggestion {
            background: #f9f9ff;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 15px;
            border-left: 3px solid #667eea;
        }

        .ai-suggestion p {
            color: #666;
            margin-bottom: 10px;
        }

        .btn {
            padding: 8px 15px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 0.9rem;
        }

        .btn:hover {
            opacity: 0.9;
        }

        .paper-info {
            margin-bottom: 20px;
        }

        .paper-info input, .paper-info textarea {
            width: 100%;
            padding: 8px;
            margin-bottom: 10px;
            border: 2px solid #e0e0e0;
            border-radius: 5px;
        }

        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            z-index: 1000;
            overflow-y: auto;
        }

        .modal-content {
            background: white;
            max-width: 800px;
            margin: 50px auto;
            padding: 40px;
            border-radius: 10px;
        }

        .close {
            float: right;
            font-size: 28px;
            font-weight: bold;
            cursor: pointer;
            color: #999;
        }

        .close:hover {
            color: #333;
        }

        .suggestions-box {
            background: #f9f9f9;
            padding: 20px;
            border-radius: 8px;
            max-height: 500px;
            overflow-y: auto;
            white-space: pre-wrap;
        }

        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }

        #notification {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 25px;
            border-radius: 5px;
            color: white;
            font-weight: 500;
            z-index: 9999;
            transition: opacity 0.3s;
        }
    </style>
</head>
<body>
    <div class="navbar">
        <h1>🔬 ResearchHub AI - Paper Editor</h1>
        <div class="navbar-links">
            <a href="/dashboard">Dashboard</a>
            <a href="/search">Search Papers</a>
            <a href="/paper-writer">Write Paper</a>
            <a href="/paper-improver">Improve Paper</a>
            <a href="/ai-tools">AI Tools</a>
            <a href="/upload">Upload PDF</a>
            <a href="/logout">Logout</a>
        </div>
    </div>

    <div class="editor-container">
        <div class="editor-main">
            <div class="editor-toolbar">
                <button onclick="savePaper()" class="primary">💾 Save</button>
                <button onclick="analyzePaper()">🔍 Analyze</button>
                <button onclick="checkGrammar()">📝 Check Grammar</button>
                <button onclick="checkCitations()">📚 Check Citations</button>
                <button onclick="exportPDF()">📄 Export PDF</button>
                <button onclick="showHistory()">⏱️ History</button>
            </div>
            <div class="editor-title">
                <input type="text" id="paperTitle" placeholder="Enter paper title...">
            </div>
            <div id="editor"></div>
        </div>

        <div class="sidebar">
            <div class="sidebar-section">
                <h3>📋 Paper Info</h3>
                <div class="paper-info">
                    <input type="text" id="paperAuthors" placeholder="Authors (comma separated)">
                    <textarea id="paperAbstract" placeholder="Abstract..." rows="4"></textarea>
                    <input type="text" id="paperKeywords" placeholder="Keywords (comma separated)">
                </div>
            </div>

            <div class="sidebar-section">
                <h3>🤖 AI Suggestions</h3>
                <div id="aiSuggestions">
                    <div class="ai-suggestion">
                        <p>Click "Analyze" to get AI suggestions for improving your paper.</p>
                    </div>
                </div>
            </div>

            <div class="sidebar-section">
                <h3>📊 Paper Stats</h3>
                <div id="paperStats">
                    <p>Words: <span id="wordCount">0</span></p>
                    <p>Characters: <span id="charCount">0</span></p>
                    <p>Paragraphs: <span id="paragraphCount">0</span></p>
                </div>
            </div>
        </div>
    </div>

    <!-- Analysis Modal -->
    <div id="analysisModal" class="modal">
        <div class="modal-content">
            <span class="close" onclick="closeModal('analysisModal')">&times;</span>
            <h2>🔍 AI Analysis Results</h2>
            <div id="analysisResults" class="suggestions-box"></div>
        </div>
    </div>

    <!-- History Modal -->
    <div id="historyModal" class="modal">
        <div class="modal-content">
            <span class="close" onclick="closeModal('historyModal')">&times;</span>
            <h2>⏱️ Version History</h2>
            <div id="historyList"></div>
        </div>
    </div>

    <script>
    // ==================== DEBUGGING ====================
    console.log('1. Script starting');
    console.log('2. Quill object exists:', typeof Quill !== 'undefined');
    console.log('3. Current URL:', window.location.href);
    console.log('4. Token exists:', !!localStorage.getItem('token'));
    
    const API_URL = '{{ api_url }}';
    let PAPER_ID = {{ paper_id|tojson }};
    const WORKSPACE_ID = {{ workspace_id|tojson }};
    const token = localStorage.getItem('token');
    
    console.log('5. API_URL:', API_URL);
    console.log('6. PAPER_ID:', PAPER_ID);
    console.log('7. WORKSPACE_ID:', WORKSPACE_ID);
    
    let quill;
    let autoSaveTimer;
    let isSaving = false;
    let lastAnalysis = '';

    if (!token) {
        console.log('8. No token, redirecting to login');
        window.location.href = '/login';
    }

    // ==================== INITIALIZATION ====================
    function initializeQuill() {
        console.log('10. initializeQuill called');
        
        const editorElement = document.getElementById('editor');
        console.log('11. Editor element found:', editorElement);
        
        if (!editorElement) {
            console.error('12. Editor element not found in DOM');
            return false;
        }
        
        console.log('13. Editor element dimensions:', {
            offsetWidth: editorElement.offsetWidth,
            offsetHeight: editorElement.offsetHeight,
            clientWidth: editorElement.clientWidth,
            clientHeight: editorElement.clientHeight
        });
        
        if (typeof Quill === 'undefined') {
            console.error('15. Quill is not loaded!');
            editorElement.innerHTML = '<div style="color: red; padding: 20px;">Error: Quill library not loaded. Check network tab.</div>';
            return false;
        }
        
        console.log('16. Quill is available, attempting initialization');
        
        try {
            editorElement.innerHTML = '';
            
            console.log('17. Creating new Quill instance');
            
            quill = new Quill('#editor', {
                theme: 'snow',
                modules: {
                    toolbar: [
                        [{ 'header': [1, 2, 3, 4, 5, 6, false] }],
                        ['bold', 'italic', 'underline', 'strike'],
                        [{ 'color': [] }, { 'background': [] }],
                        [{ 'list': 'ordered'}, { 'list': 'bullet' }],
                        [{ 'indent': '-1'}, { 'indent': '+1' }],
                        ['blockquote', 'code-block'],
                        [{ 'align': [] }],
                        ['link', 'image'],
                        ['clean']
                    ]
                },
                placeholder: 'Start writing your research paper...'
            });
            
            console.log('18. Quill instance created:', quill);
            
            // Add test content to verify it's working
            quill.setText('Test content - if you can see this, Quill is working!');
            
            setTimeout(() => {
                const qlContainer = document.querySelector('.ql-container');
                const qlToolbar = document.querySelector('.ql-toolbar');
                const qlEditor = document.querySelector('.ql-editor');
                
                console.log('19. Quill container found:', qlContainer);
                console.log('20. Quill toolbar found:', qlToolbar);
                console.log('21. Quill editor found:', qlEditor);
                
                if (qlContainer) {
                    console.log('22. Container styles:', window.getComputedStyle(qlContainer));
                }
                
                if (qlEditor) {
                    console.log('23. Editor content:', qlEditor.innerHTML);
                    console.log('24. Editor visible:', window.getComputedStyle(qlEditor).display !== 'none');
                }
            }, 500);
            
            // Set up event listeners
            quill.on('text-change', function() {
                updateStats();
                
                if (autoSaveTimer) {
                    clearTimeout(autoSaveTimer);
                }
                
                if (document.getElementById('paperTitle').value) {
                    autoSaveTimer = setTimeout(() => {
                        savePaper(false);
                    }, 3000);
                }
            });
            
            document.getElementById('paperTitle').addEventListener('input', function() {
                if (autoSaveTimer) {
                    clearTimeout(autoSaveTimer);
                }
                if (this.value) {
                    autoSaveTimer = setTimeout(() => {
                        savePaper(false);
                    }, 3000);
                }
            });
            
            updateStats();
            return true;
            
        } catch (error) {
            console.error('25. Quill initialization error:', error);
            editorElement.innerHTML = '<div style="color: red; padding: 20px;">Error initializing editor: ' + error.message + '</div>';
            return false;
        }
    }

    // Try multiple events to ensure DOM is ready
    if (document.readyState === 'loading') {
        console.log('29. Document still loading, adding DOMContentLoaded listener');
        document.addEventListener('DOMContentLoaded', function() {
            console.log('30. DOMContentLoaded fired');
            initializeQuill();
            
            if (PAPER_ID) {
                setTimeout(() => loadPaper(), 500);
            } else {
                const urlParams = new URLSearchParams(window.location.search);
                const templateId = urlParams.get('template');
                if (templateId) {
                    setTimeout(() => loadTemplate(templateId), 500);
                }
            }
        });
    } else {
        console.log('31. Document already loaded, initializing now');
        initializeQuill();
        
        if (PAPER_ID) {
            setTimeout(() => loadPaper(), 500);
        } else {
            const urlParams = new URLSearchParams(window.location.search);
            const templateId = urlParams.get('template');
            if (templateId) {
                setTimeout(() => loadTemplate(templateId), 500);
            }
        }
    }

    window.addEventListener('load', function() {
        console.log('32. Window load event fired');
        if (!quill) {
            console.log('33. Quill not initialized yet, trying again');
            initializeQuill();
        }
    });

    // ==================== CORE FUNCTIONS ====================
    function updateStats() {
        if (!quill) return;
        
        const text = quill.getText();
        const words = text.trim().split(/\\s+/).filter(w => w.length > 0).length;
        const chars = text.length;
        const paragraphs = text.split(String.fromCharCode(10,10)).filter(p => p.trim().length > 0).length;
        
        document.getElementById('wordCount').textContent = words;
        document.getElementById('charCount').textContent = chars;
        document.getElementById('paragraphCount').textContent = paragraphs;
    }

    async function loadPaper() {
        try {
            const response = await fetch(`${API_URL}/api/research-papers/${PAPER_ID}`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });

            if (response.ok) {
                const data = await response.json();
                const paper = data.paper;
                
                document.getElementById('paperTitle').value = paper.title || '';
                document.getElementById('paperAuthors').value = paper.authors ? paper.authors.map(a => a.name).join(', ') : '';
                document.getElementById('paperAbstract').value = paper.abstract || '';
                document.getElementById('paperKeywords').value = paper.keywords ? paper.keywords.join(', ') : '';
                
                quill.root.innerHTML = paper.content || '';
                updateStats();
                showNotification('Paper loaded successfully', 'success');
            } else if (response.status === 404) {
                showNotification('Paper not found', 'error');
            } else {
                showNotification('Error loading paper', 'error');
            }
        } catch (error) {
            console.error('Error loading paper:', error);
            showNotification('Network error loading paper', 'error');
        }
    }

    async function loadTemplate(templateId) {
        try {
            const response = await fetch(`${API_URL}/api/research-papers/templates`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });

            if (response.ok) {
                const data = await response.json();
                const template = data.templates.find(t => t.id == templateId);
                
                if (template) {
                    let initialContent = '<h1>' + (template.name || 'Untitled') + '</h1><p><br></p>';
                    
                    if (template.structure && template.structure.sections) {
                        template.structure.sections.forEach(section => {
                            if (section !== 'Title') {
                                initialContent += '<h2>' + section + '</h2><p>Write your ' + section.toLowerCase() + ' here...</p><p><br></p>';
                            }
                        });
                    }
                    
                    quill.root.innerHTML = initialContent;
                    showNotification('Template "' + template.name + '" loaded', 'success');
                }
            }
        } catch (error) {
            console.error('Error loading template:', error);
        }
    }

    async function savePaper(showAlert = true) {
        const title = document.getElementById('paperTitle').value.trim();
        const authors = document.getElementById('paperAuthors').value.split(',').map(name => ({
            name: name.trim(),
            role: 'author'
        })).filter(a => a.name);
        const abstract = document.getElementById('paperAbstract').value;
        const keywords = document.getElementById('paperKeywords').value.split(',').map(k => k.trim()).filter(k => k);
        const content = quill.root.innerHTML;

        if (!title) {
            if (showAlert) {
                alert('Please enter a title before saving');
            }
            return false;
        }

        if (isSaving) {
            return false;
        }

        isSaving = true;
        const saveBtn = document.querySelector('button[onclick="savePaper()"]');
        const originalText = saveBtn ? saveBtn.textContent : 'Save';
        
        if (saveBtn) {
            saveBtn.textContent = '💾 Saving...';
            saveBtn.disabled = true;
        }

        const paperData = {
            title: title,
            authors: authors,
            abstract: abstract,
            keywords: keywords,
            content: content
        };

        try {
            let response;
            let result;
            
            if (PAPER_ID) {
                response = await fetch(`${API_URL}/api/research-papers/${PAPER_ID}`, {
                    method: 'PUT',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(paperData)
                });
            } else {
                response = await fetch(`${API_URL}/api/workspaces/${WORKSPACE_ID}/research-papers`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(paperData)
                });
                
                if (response.ok) {
                    result = await response.json();
                    const newUrl = '/paper-editor/' + WORKSPACE_ID + '/' + result.paper_id;
                    window.history.pushState({ path: newUrl }, '', newUrl);
                    
                    // Update PAPER_ID
                    PAPER_ID = result.paper_id;
                }
            }

            if (response.ok) {
                if (showAlert) {
                    showNotification('Paper saved successfully!', 'success');
                }
                
                if (autoSaveTimer) {
                    clearTimeout(autoSaveTimer);
                }
                
                return true;
            } else {
                const errorData = await response.json();
                showNotification(errorData.message || 'Failed to save paper', 'error');
                return false;
            }
        } catch (error) {
            console.error('Save error:', error);
            showNotification('Network error while saving', 'error');
            return false;
        } finally {
            isSaving = false;
            if (saveBtn) {
                saveBtn.textContent = originalText;
                saveBtn.disabled = false;
            }
        }
    }

    function showNotification(message, type) {
        let notification = document.getElementById('notification');
        if (!notification) {
            notification = document.createElement('div');
            notification.id = 'notification';
            document.body.appendChild(notification);
        }

        notification.style.backgroundColor = type === 'success' ? '#4CAF50' : '#f44336';
        notification.textContent = message;
        notification.style.opacity = '1';

        setTimeout(() => {
            notification.style.opacity = '0';
        }, 3000);
    }

    // ==================== AI FUNCTIONS ====================
    async function analyzePaper() {
        if (!await savePaper(false)) {
            if (!confirm('Would you like to save before analyzing?')) {
                return;
            }
            await savePaper(false);
        }
        
        const content = quill.root.innerHTML;
        
        showModal('analysisModal');
        document.getElementById('analysisResults').innerHTML = '<div class="loading">🤔 Analyzing your paper...</div>';

        try {
            const response = await fetch(`${API_URL}/api/analysis/improve-paper`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ content: content })
            });

            if (response.ok) {
                const data = await response.json();
                lastAnalysis = data.suggestions;
                document.getElementById('analysisResults').innerHTML = data.suggestions.replace(/\\n/g, '<br>');
                
                document.getElementById('aiSuggestions').innerHTML = `
                    <div class="ai-suggestion">
                        <p>${data.suggestions.substring(0, 200)}...</p>
                        <button class="btn" onclick="showFullAnalysis()">View Full Analysis</button>
                    </div>
                `;
            } else {
                document.getElementById('analysisResults').innerHTML = 'Error analyzing paper';
            }
        } catch (error) {
            document.getElementById('analysisResults').innerHTML = 'Network error';
        }
    }

    async function checkGrammar() {
        const text = quill.getText();
        
        showModal('analysisModal');
        document.getElementById('analysisResults').innerHTML = '<div class="loading">📝 Checking grammar...</div>';

        try {
            const response = await fetch(`${API_URL}/api/analysis/grammar-check`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ text: text })
            });

            if (response.ok) {
                const data = await response.json();
                document.getElementById('analysisResults').innerHTML = data.analysis.replace(/\\n/g, '<br>');
            } else {
                document.getElementById('analysisResults').innerHTML = 'Error checking grammar';
            }
        } catch (error) {
            document.getElementById('analysisResults').innerHTML = 'Network error';
        }
    }

    async function checkCitations() {
        const content = quill.root.innerHTML;
        
        showModal('analysisModal');
        document.getElementById('analysisResults').innerHTML = '<div class="loading">📚 Checking citations...</div>';

        try {
            const response = await fetch(`${API_URL}/api/analysis/citation-check`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ content: content })
            });

            if (response.ok) {
                const data = await response.json();
                document.getElementById('analysisResults').innerHTML = data.analysis.replace(/\\n/g, '<br>');
            } else {
                document.getElementById('analysisResults').innerHTML = 'Error checking citations';
            }
        } catch (error) {
            document.getElementById('analysisResults').innerHTML = 'Network error';
        }
    }

    function showFullAnalysis() {
        document.getElementById('analysisResults').innerHTML = lastAnalysis.replace(/\\n/g, '<br>');
        showModal('analysisModal');
    }

    // ==================== HISTORY FUNCTIONS ====================
    async function showHistory() {
        if (!PAPER_ID) {
            alert('Save the paper first to see history');
            return;
        }

        showModal('historyModal');
        document.getElementById('historyList').innerHTML = '<div class="loading">Loading history...</div>';
        
        try {
            const response = await fetch(`${API_URL}/api/research-papers/${PAPER_ID}/revisions`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });

            if (response.ok) {
                const data = await response.json();
                const historyList = document.getElementById('historyList');
                
                if (data.revisions.length === 0) {
                    historyList.innerHTML = '<p style="text-align: center; color: #666;">No revision history yet</p>';
                } else {
                    historyList.innerHTML = data.revisions.map(rev => 
                        '<div class="ai-suggestion" style="cursor: pointer;" onclick="restoreVersion(' + rev.version + ')">' +
                            '<p><strong>Version ' + rev.version + '</strong></p>' +
                            '<p>' + new Date(rev.created_at).toLocaleString() + '</p>' +
                            '<small>Click to restore</small>' +
                        '</div>'
                    ).join('');
                }
            }
        } catch (error) {
            document.getElementById('historyList').innerHTML = 'Error loading history';
        }
    }

    async function restoreVersion(version) {
        if (confirm('Restore to version ' + version + '? Current changes will be lost.')) {
            try {
                const response = await fetch(`${API_URL}/api/research-papers/${PAPER_ID}/revisions/${version}`, {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                
                if (response.ok) {
                    const data = await response.json();
                    quill.root.innerHTML = data.content;
                    showNotification('Restored to version ' + version, 'success');
                    closeModal('historyModal');
                }
            } catch (error) {
                showNotification('Error restoring version', 'error');
            }
        }
    }

    // ==================== UTILITY FUNCTIONS ====================
    function exportPDF() {
        const title = document.getElementById('paperTitle').value || 'Untitled';
        const content = quill.root.innerHTML;
        const win = window.open('', '_blank');
        win.document.write(
            '<html>' +
            '<head>' +
                '<title>' + title + '</title>' +
                '<style>' +
                    'body { ' +
                        'font-family: Arial, sans-serif; ' +
                        'padding: 40px; ' +
                        'max-width: 800px; ' +
                        'margin: 0 auto;' +
                    '}' +
                    'h1 { color: #333; }' +
                '</style>' +
            '</head>' +
            '<body>' +
                '<h1>' + title + '</h1>' +
                content +
            '</body>' +
            '</html>'
        );
        win.document.close();
        win.print();
    }

    function showModal(modalId) {
        document.getElementById(modalId).style.display = 'block';
    }

    function closeModal(modalId) {
        document.getElementById(modalId).style.display = 'none';
    }

    // ==================== WINDOW EVENTS ====================
    window.addEventListener('beforeunload', function(e) {
        if (quill && document.getElementById('paperTitle').value && !isSaving) {
            e.preventDefault();
            e.returnValue = 'You have unsaved changes. Are you sure you want to leave?';
        }
    });

    window.addEventListener('pagehide', function() {
        if (quill && document.getElementById('paperTitle').value && !isSaving) {
            savePaper(false);
        }
    });

    // Make functions globally available
    window.savePaper = savePaper;
    window.analyzePaper = analyzePaper;
    window.checkGrammar = checkGrammar;
    window.checkCitations = checkCitations;
    window.exportPDF = exportPDF;
    window.showHistory = showHistory;
    window.restoreVersion = restoreVersion;
    window.showModal = showModal;
    window.closeModal = closeModal;
    window.showFullAnalysis = showFullAnalysis;
    </script>
</body>
</html>
"""

PAPER_IMPROVER_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Improve Paper - ResearchHub AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
        }

        .navbar {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .navbar h1 {
            font-size: 1.5rem;
        }

        .navbar-links {
            display: flex;
            gap: 20px;
        }

        .navbar-links a {
            color: white;
            text-decoration: none;
            padding: 8px 15px;
            border-radius: 5px;
            transition: background 0.3s;
        }

        .navbar-links a:hover {
            background: rgba(255,255,255,0.2);
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 20px;
        }

        .improver-section {
            background: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .upload-area {
            border: 3px dashed #667eea;
            border-radius: 10px;
            padding: 60px 20px;
            margin: 30px 0;
            cursor: pointer;
            transition: background 0.3s;
            text-align: center;
        }

        .upload-area:hover {
            background: #f9f9ff;
        }

        .upload-area.drag-over {
            background: #f0f0ff;
            border-color: #5568d3;
        }

        .upload-icon {
            font-size: 4rem;
            margin-bottom: 20px;
        }

        input[type="file"] {
            display: none;
        }

        .btn {
            padding: 15px 40px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
        }

        .btn:hover {
            opacity: 0.9;
        }

        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .file-info {
            background: #f9f9f9;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
        }

        .analysis-section {
            margin-top: 40px;
            display: none;
        }

        .analysis-tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            border-bottom: 2px solid #f0f0f0;
            padding-bottom: 10px;
        }

        .tab {
            padding: 10px 20px;
            cursor: pointer;
            border-radius: 5px;
            transition: background 0.3s;
        }

        .tab:hover {
            background: #f0f0f0;
        }

        .tab.active {
            background: #667eea;
            color: white;
        }

        .analysis-content {
            background: #f9f9f9;
            padding: 30px;
            border-radius: 8px;
            white-space: pre-wrap;
            max-height: 500px;
            overflow-y: auto;
        }

        .suggestion-card {
            background: white;
            border-left: 3px solid #667eea;
            padding: 20px;
            margin-bottom: 15px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }

        .suggestion-card h4 {
            color: #667eea;
            margin-bottom: 10px;
        }

        .action-btn {
            margin-top: 10px;
            padding: 8px 15px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
        }

        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="navbar">
        <h1>🔬 ResearchHub AI - Paper Improver</h1>
        <div class="navbar-links">
    <a href="/dashboard">Dashboard</a>
    <a href="/search">Search Papers</a>
    <a href="/paper-writer">Write Paper</a>
    <a href="/paper-improver">Improve Paper</a>
    <a href="/ai-tools">AI Tools</a>
    <a href="/upload">Upload PDF</a>
    <a href="/logout">Logout</a>
</div>
    </div>

    <div class="container">
        <div class="improver-section">
            <h2 style="margin-bottom: 20px;">📝 Improve Your Research Paper</h2>
            <p style="color: #666; margin-bottom: 30px;">Upload your incomplete or error-prone paper and get AI-powered suggestions for improvement</p>

            <div class="upload-area" id="uploadArea">
                <div class="upload-icon">📄</div>
                <h3 style="margin-bottom: 10px;">Drop your paper here</h3>
                <p style="color: #666; margin-bottom: 20px;">Supports: .txt, .pdf, or paste directly</p>
                <button class="btn" onclick="document.getElementById('fileInput').click()">
                    Browse Files
                </button>
                <input type="file" id="fileInput" accept=".txt,.pdf" onchange="handleFile(this.files[0])">
            </div>

            <div style="text-align: center; margin: 20px 0;">
                <span style="color: #999;">or</span>
            </div>

            <textarea id="paperText" rows="10" style="width: 100%; padding: 15px; border: 2px solid #e0e0e0; border-radius: 8px; font-size: 1rem; margin-bottom: 20px;" placeholder="Paste your paper text here..."></textarea>

            <div style="display: flex; gap: 20px; justify-content: center;">
                <select id="paperType" style="padding: 15px; border: 2px solid #e0e0e0; border-radius: 8px; font-size: 1rem;">
                    <option value="research article">Research Article</option>
                    <option value="literature review">Literature Review</option>
                    <option value="case study">Case Study</option>
                    <option value="thesis">Thesis/Dissertation</option>
                </select>
                <button class="btn" onclick="analyzePaper()" id="analyzeBtn">🔍 Analyze Paper</button>
            </div>

            <div id="fileInfo" class="file-info" style="display: none;"></div>

            <div id="analysisSection" class="analysis-section">
                <h3 style="margin-bottom: 20px;">AI Improvement Suggestions</h3>
                
                <div class="analysis-tabs">
                    <div class="tab active" onclick="switchTab('overall')">Overall</div>
                    <div class="tab" onclick="switchTab('structure')">Structure</div>
                    <div class="tab" onclick="switchTab('grammar')">Grammar</div>
                    <div class="tab" onclick="switchTab('citations')">Citations</div>
                </div>

                <div id="analysisContent" class="analysis-content">
                    Click "Analyze Paper" to get AI suggestions
                </div>
            </div>
        </div>
    </div>

    <script>
        const API_URL = '{{ api_url }}';
        const token = localStorage.getItem('token');
        let currentAnalysis = null;
        let selectedFile = null;

        if (!token) {
            window.location.href = '/login';
        }

        // Drag and drop
        const uploadArea = document.getElementById('uploadArea');

        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('drag-over');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('drag-over');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('drag-over');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFile(files[0]);
            }
        });

        async function handleFile(file) {
            if (!file) return;

            selectedFile = file;
            const fileInfo = document.getElementById('fileInfo');
            
            if (file.type === 'application/pdf') {
                // For PDFs, we'd need to extract text on backend
                fileInfo.innerHTML = `
                    <h4>Selected File:</h4>
                    <p><strong>${file.name}</strong> (${(file.size / 1024).toFixed(2)} KB)</p>
                    <p>PDF detected. Will extract text on analysis.</p>
                `;
            } else {
                // For text files, read content
                const reader = new FileReader();
                reader.onload = function(e) {
                    document.getElementById('paperText').value = e.target.result;
                };
                reader.readAsText(file);
                
                fileInfo.innerHTML = `
                    <h4>Selected File:</h4>
                    <p><strong>${file.name}</strong> loaded successfully!</p>
                `;
            }
            
            fileInfo.style.display = 'block';
        }

        async function analyzePaper() {
            let content = document.getElementById('paperText').value;
            const paperType = document.getElementById('paperType').value;
            const btn = document.getElementById('analyzeBtn');
            
            // If PDF selected, upload and extract
            if (selectedFile && selectedFile.type === 'application/pdf') {
                // For simplicity, we'll use the textarea content
                // In production, you'd upload to backend for PDF text extraction
                alert('For PDF files, please extract text first or paste content');
                return;
            }

            if (!content.trim()) {
                alert('Please enter or upload paper content');
                return;
            }

            btn.disabled = true;
            btn.textContent = 'Analyzing...';
            document.getElementById('analysisSection').style.display = 'block';
            document.getElementById('analysisContent').innerHTML = '<div class="loading">🤔 AI is analyzing your paper...</div>';

            try {
                const response = await fetch(`${API_URL}/api/analysis/improve-paper`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ content, paper_type: paperType })
                });

                if (response.ok) {
                    const data = await response.json();
                    currentAnalysis = data.suggestions;
                    displayAnalysis('overall');
                } else {
                    document.getElementById('analysisContent').innerHTML = 'Error analyzing paper';
                }
            } catch (error) {
                document.getElementById('analysisContent').innerHTML = 'Network error';
            } finally {
                btn.disabled = false;
                btn.textContent = '🔍 Analyze Paper';
            }
        }

        function displayAnalysis(section) {
            if (!currentAnalysis) return;

            // Parse the analysis into sections (simplified)
            const sections = currentAnalysis.split(/\\d\\.\\s+[A-Z]+:/);
            
            let content = '';
            switch(section) {
                case 'overall':
                    content = currentAnalysis;
                    break;
                case 'structure':
                    content = sections[1] || 'No structure analysis available';
                    break;
                case 'grammar':
                    content = sections[4] || 'No grammar analysis available';
                    break;
                case 'citations':
                    content = sections[5] || 'No citation analysis available';
                    break;
            }

            document.getElementById('analysisContent').innerHTML = content.replace(/\\n/g, '<br>');
        }

        function switchTab(tab) {
            // Update active tab
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            event.target.classList.add('active');
            
            displayAnalysis(tab);
        }
    </script>
</body>
</html>
"""

PAPER_WRITER_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Write Paper - ResearchHub AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
        }

        .navbar {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .navbar h1 {
            font-size: 1.5rem;
        }

        .navbar-links {
            display: flex;
            gap: 20px;
        }

        .navbar-links a {
            color: white;
            text-decoration: none;
            padding: 8px 15px;
            border-radius: 5px;
            transition: background 0.3s;
        }

        .navbar-links a:hover {
            background: rgba(255,255,255,0.2);
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 20px;
        }

        .template-section {
            background: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .template-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }

        .template-card {
            border: 2px solid #e0e0e0;
            padding: 30px;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s;
            text-align: center;
        }

        .template-card:hover {
            border-color: #667eea;
            transform: translateY(-3px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2);
        }

        .template-card.selected {
            border-color: #667eea;
            background: #f9f9ff;
        }

        .template-icon {
            font-size: 3rem;
            margin-bottom: 15px;
        }

        .template-card h3 {
            color: #667eea;
            margin-bottom: 10px;
        }

        .template-card p {
            color: #666;
            font-size: 0.9rem;
        }

        .workspace-select {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1rem;
            margin-bottom: 20px;
        }

        .btn {
            padding: 15px 40px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
        }

        .btn:hover {
            opacity: 0.9;
        }

        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="navbar">
        <h1>🔬 ResearchHub AI - Paper Writer</h1>
        <div class="navbar-links">
    <a href="/dashboard">Dashboard</a>
    <a href="/search">Search Papers</a>
    <a href="/paper-writer">Write Paper</a>
    <a href="/paper-improver">Improve Paper</a>
    <a href="/ai-tools">AI Tools</a>
    <a href="/upload">Upload PDF</a>
    <a href="/logout">Logout</a>
</div>
    </div>

    <div class="container">
        <div class="template-section">
            <h2 style="margin-bottom: 20px;">📝 Start Writing Your Research Paper</h2>
            <p style="color: #666; margin-bottom: 30px;">Choose a template to get started with a structured format</p>

            <select id="workspaceSelect" class="workspace-select">
                <option value="">Loading workspaces...</option>
            </select>

            <div id="templates" class="template-grid">
                <div class="loading">Loading templates...</div>
            </div>

            <div style="text-align: center; margin-top: 30px;">
                <button class="btn" onclick="createPaper()" id="createBtn" disabled>Start Writing</button>
            </div>
        </div>
    </div>

    <script>
        const API_URL = '{{ api_url }}';
        const token = localStorage.getItem('token');
        let selectedTemplate = null;
        let workspaces = [];

        if (!token) {
            window.location.href = '/login';
        }

        async function loadWorkspaces() {
            try {
                const response = await fetch(`${API_URL}/api/workspaces`, {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                
                if (response.ok) {
                    const data = await response.json();
                    workspaces = data.workspaces;
                    const select = document.getElementById('workspaceSelect');
                    select.innerHTML = '<option value="">Select workspace...</option>' +
                        workspaces.map(ws => 
                            `<option value="${ws.id}">${ws.name}</option>`
                        ).join('');
                }
            } catch (error) {
                console.error('Error loading workspaces:', error);
            }
        }

        async function loadTemplates() {
            try {
                const response = await fetch(`${API_URL}/api/research-papers/templates`, {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                
                if (response.ok) {
                    const data = await response.json();
                    displayTemplates(data.templates);
                }
            } catch (error) {
                document.getElementById('templates').innerHTML = 'Error loading templates';
            }
        }

        function displayTemplates(templates) {
            const container = document.getElementById('templates');
            
            container.innerHTML = templates.map(t => `
                <div class="template-card" onclick="selectTemplate(${t.id})" id="template-${t.id}">
                    <div class="template-icon">📄</div>
                    <h3>${t.name}</h3>
                    <p>${t.description || 'No description'}</p>
                    ${t.is_default ? '<span style="color: #667eea;">★ Default</span>' : ''}
                </div>
            `).join('');
        }

        function selectTemplate(templateId) {
            // Remove selected class from all
            document.querySelectorAll('.template-card').forEach(c => {
                c.classList.remove('selected');
            });
            
            // Add selected class to chosen template
            document.getElementById(`template-${templateId}`).classList.add('selected');
            selectedTemplate = templateId;
            
            // Enable create button if workspace selected
            const workspaceId = document.getElementById('workspaceSelect').value;
            document.getElementById('createBtn').disabled = !workspaceId;
        }

        function createPaper() {
            const workspaceId = document.getElementById('workspaceSelect').value;
            
            if (!workspaceId) {
                alert('Please select a workspace');
                return;
            }

            if (!selectedTemplate) {
                alert('Please select a template');
                return;
            }

            // Redirect to editor with template
            window.location.href = `/paper-editor/${workspaceId}?template=${selectedTemplate}`;
        }

        // Handle workspace selection
        document.getElementById('workspaceSelect').addEventListener('change', function() {
            document.getElementById('createBtn').disabled = !this.value || !selectedTemplate;
        });

        // Load data on page load
        loadWorkspaces();
        loadTemplates();
    </script>
</body>
</html>
"""

INDEX_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ResearchHub AI - Intelligent Research Management</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #333;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 20px;
            text-align: center;
        }

        .hero {
            background: white;
            border-radius: 20px;
            padding: 60px 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }

        h1 {
            font-size: 3.5rem;
            margin-bottom: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .subtitle {
            font-size: 1.3rem;
            color: #666;
            margin-bottom: 40px;
        }

        .features {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 30px;
            margin: 40px 0;
        }

        .feature {
            padding: 30px;
            background: #f8f9fa;
            border-radius: 10px;
            transition: transform 0.3s;
        }

        .feature:hover {
            transform: translateY(-5px);
        }

        .feature-icon {
            font-size: 3rem;
            margin-bottom: 15px;
        }

        .feature h3 {
            color: #667eea;
            margin-bottom: 10px;
        }

        .cta-buttons {
            display: flex;
            gap: 20px;
            justify-content: center;
            margin-top: 40px;
        }

        .btn {
            padding: 15px 40px;
            font-size: 1.1rem;
            border: none;
            border-radius: 50px;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            transition: all 0.3s;
            font-weight: 600;
        }

        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .btn-primary:hover {
            transform: scale(1.05);
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
        }

        .btn-secondary {
            background: white;
            color: #667eea;
            border: 2px solid #667eea;
        }

        .btn-secondary:hover {
            background: #667eea;
            color: white;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="hero">
            <h1>🔬 ResearchHub AI</h1>
            <p class="subtitle">Intelligent Research Paper Management with Agentic AI</p>
            
            <div class="features">
                <div class="feature">
                    <div class="feature-icon">🔍</div>
                    <h3>Smart Search</h3>
                    <p>Search across multiple academic databases with intelligent filtering</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">🤖</div>
                    <h3>AI Assistant</h3>
                    <p>Chat with Groq Llama 3.3 70B about your research papers</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">📚</div>
                    <h3>Organization</h3>
                    <p>Manage multiple workspaces for different research projects</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">⚡</div>
                    <h3>Analysis Tools</h3>
                    <p>Generate summaries, insights, and literature reviews instantly</p>
                </div>
            </div>

            <div class="cta-buttons">
                <a href="/register" class="btn btn-primary">Get Started</a>
                <a href="/login" class="btn btn-secondary">Sign In</a>
            </div>
        </div>
    </div>
</body>
</html>
"""

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login - ResearchHub AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .login-container {
            background: white;
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            width: 100%;
            max-width: 450px;
        }

        .logo {
            text-align: center;
            margin-bottom: 30px;
        }

        .logo h1 {
            font-size: 2.5rem;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .form-group {
            margin-bottom: 20px;
        }

        label {
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-weight: 600;
        }

        input {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1rem;
            transition: border-color 0.3s;
        }

        input:focus {
            outline: none;
            border-color: #667eea;
        }

        .btn {
            width: 100%;
            padding: 14px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.3s;
        }

        .btn:hover {
            transform: translateY(-2px);
        }

        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .error {
            background: #fee;
            color: #c33;
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 20px;
            display: none;
        }

        .success {
            background: #efe;
            color: #3c3;
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 20px;
            display: none;
        }

        .links {
            text-align: center;
            margin-top: 20px;
        }

        .links a {
            color: #667eea;
            text-decoration: none;
        }

        .links a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="login-container">
        <div class="logo">
            <h1>🔬 ResearchHub AI</h1>
            <p>Sign in to continue</p>
        </div>

        <div id="error" class="error"></div>
        <div id="success" class="success"></div>

        <form id="loginForm">
            <div class="form-group">
                <label for="email">Email</label>
                <input type="email" id="email" name="email" required>
            </div>

            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" name="password" required>
            </div>

            <button type="submit" class="btn" id="loginBtn">Sign In</button>
        </form>

        <div class="links">
            <p>Don't have an account? <a href="/register">Sign up</a></p>
            <p><a href="/">← Back to home</a></p>
        </div>
    </div>

    # In the LOGIN_TEMPLATE, update the script section (around line 600-650)

<script>
    const API_URL = '{{ api_url }}';

    document.getElementById('loginForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const btn = document.getElementById('loginBtn');
        const errorDiv = document.getElementById('error');
        const successDiv = document.getElementById('success');

        errorDiv.style.display = 'none';
        successDiv.style.display = 'none';
        btn.disabled = true;
        btn.textContent = 'Signing in...';

        try {
            const response = await fetch(`${API_URL}/api/auth/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email, password })
            });

            const data = await response.json();

            if (response.ok) {
                // Store token and user data
                localStorage.setItem('token', data.token);
                localStorage.setItem('user', JSON.stringify(data.user));
                
                successDiv.textContent = 'Login successful! Redirecting...';
                successDiv.style.display = 'block';
                // In the login script, after setting localStorage
                console.log('Token stored:', localStorage.getItem('token'));
                console.log('User stored:', localStorage.getItem('user'));
                
                // Add a small delay to ensure storage is complete
                setTimeout(() => {
                    window.location.href = '/dashboard';
                }, 500); // Reduced to 500ms for better UX
            } else {
                errorDiv.textContent = data.message || 'Login failed';
                errorDiv.style.display = 'block';
                btn.disabled = false;
                btn.textContent = 'Sign In';
            }
        } catch (error) {
            errorDiv.textContent = 'Network error. Please check if the backend is running.';
            errorDiv.style.display = 'block';
            btn.disabled = false;
            btn.textContent = 'Sign In';
        }
    });
</script>
</body>
</html>
"""

REGISTER_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Register - ResearchHub AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }

        .register-container {
            background: white;
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            width: 100%;
            max-width: 450px;
        }

        .logo {
            text-align: center;
            margin-bottom: 30px;
        }

        .logo h1 {
            font-size: 2.5rem;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .form-group {
            margin-bottom: 20px;
        }

        label {
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-weight: 600;
        }

        input {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1rem;
            transition: border-color 0.3s;
        }

        input:focus {
            outline: none;
            border-color: #667eea;
        }

        .btn {
            width: 100%;
            padding: 14px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.3s;
        }

        .btn:hover {
            transform: translateY(-2px);
        }

        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .error {
            background: #fee;
            color: #c33;
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 20px;
            display: none;
        }

        .success {
            background: #efe;
            color: #3c3;
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 20px;
            display: none;
        }

        .links {
            text-align: center;
            margin-top: 20px;
        }

        .links a {
            color: #667eea;
            text-decoration: none;
        }

        .links a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="register-container">
        <div class="logo">
            <h1>🔬 ResearchHub AI</h1>
            <p>Create your account</p>
        </div>

        <div id="error" class="error"></div>
        <div id="success" class="success"></div>

        <form id="registerForm">
            <div class="form-group">
                <label for="name">Full Name</label>
                <input type="text" id="name" name="name" required>
            </div>

            <div class="form-group">
                <label for="email">Email</label>
                <input type="email" id="email" name="email" required>
            </div>

            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" name="password" required minlength="6">
            </div>

            <div class="form-group">
                <label for="confirmPassword">Confirm Password</label>
                <input type="password" id="confirmPassword" name="confirmPassword" required>
            </div>

            <button type="submit" class="btn" id="registerBtn">Create Account</button>
        </form>

        <div class="links">
            <p>Already have an account? <a href="/login">Sign in</a></p>
            <p><a href="/">← Back to home</a></p>
        </div>
    </div>

    <script>
        const API_URL = '{{ api_url }}';

        document.getElementById('registerForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const name = document.getElementById('name').value;
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirmPassword').value;
            const btn = document.getElementById('registerBtn');
            const errorDiv = document.getElementById('error');
            const successDiv = document.getElementById('success');

            errorDiv.style.display = 'none';
            successDiv.style.display = 'none';

            if (password !== confirmPassword) {
                errorDiv.textContent = 'Passwords do not match';
                errorDiv.style.display = 'block';
                return;
            }

            btn.disabled = true;
            btn.textContent = 'Creating account...';

            try {
                const response = await fetch(`${API_URL}/api/auth/register`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ name, email, password })
                });

                const data = await response.json();

                if (response.ok) {
                    successDiv.textContent = 'Account created successfully! Redirecting to login...';
                    successDiv.style.display = 'block';
                    
                    setTimeout(() => {
                        window.location.href = '/login';
                    }, 2000);
                } else {
                    errorDiv.textContent = data.message || 'Registration failed';
                    errorDiv.style.display = 'block';
                    btn.disabled = false;
                    btn.textContent = 'Create Account';
                }
            } catch (error) {
                errorDiv.textContent = 'Network error. Please check if the backend is running.';
                errorDiv.style.display = 'block';
                btn.disabled = false;
                btn.textContent = 'Create Account';
            }
        });
    </script>
</body>
</html>
"""

DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard - ResearchHub AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
        }

        .navbar {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .navbar h1 {
            font-size: 1.5rem;
        }

        .navbar-links {
            display: flex;
            gap: 20px;
        }

        .navbar-links a {
            color: white;
            text-decoration: none;
            padding: 8px 15px;
            border-radius: 5px;
            transition: background 0.3s;
        }

        .navbar-links a:hover {
            background: rgba(255,255,255,0.2);
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 20px;
        }

        .welcome {
            background: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .welcome h2 {
            color: #667eea;
            margin-bottom: 10px;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }

        .stat-number {
            font-size: 2.5rem;
            font-weight: bold;
            color: #667eea;
        }

        .stat-label {
            color: #666;
            margin-top: 5px;
        }

        .section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .section h3 {
            margin-bottom: 20px;
            color: #333;
        }

        .workspaces-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 20px;
        }

        .workspace-card {
            border: 2px solid #e0e0e0;
            padding: 20px;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s;
        }

        .workspace-card:hover {
            border-color: #667eea;
            transform: translateY(-3px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2);
        }

        .workspace-card h4 {
            color: #667eea;
            margin-bottom: 10px;
        }

        .workspace-meta {
            display: flex;
            justify-content: space-between;
            color: #666;
            font-size: 0.9rem;
            margin-top: 15px;
        }

        .btn {
            padding: 12px 25px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
            transition: transform 0.3s;
        }

        .btn:hover {
            transform: translateY(-2px);
        }

        .create-workspace-form {
            display: none;
            margin-top: 20px;
            padding: 20px;
            background: #f9f9f9;
            border-radius: 8px;
        }

        .form-group {
            margin-bottom: 15px;
        }

        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
        }

        .form-group input,
        .form-group textarea {
            width: 100%;
            padding: 10px;
            border: 2px solid #e0e0e0;
            border-radius: 5px;
            font-size: 1rem;
        }

        .form-group input:focus,
        .form-group textarea:focus {
            outline: none;
            border-color: #667eea;
        }

        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="navbar">
        <h1>🔬 ResearchHub AI</h1>
        <div class="navbar-links">
    <a href="/dashboard">Dashboard</a>
    <a href="/search">Search Papers</a>
    <a href="/paper-writer">Write Paper</a>
    <a href="/paper-improver">Improve Paper</a>
    <a href="/ai-tools">AI Tools</a>
    <a href="/upload">Upload PDF</a>
    <a href="/logout">Logout</a>
</div>
    </div>

    <div class="container">
        <div class="welcome">
            <h2>Welcome back, <span id="userName">Researcher</span>!</h2>
            <p>Manage your research workspaces and papers</p>
        </div>

        <div class="stats">
    <div class="stat-card">
        <div class="stat-number" id="workspaceCount">0</div>
        <div class="stat-label">Workspaces</div>
    </div>
    <div class="stat-card">
        <div class="stat-number" id="paperCount">0</div>
        <div class="stat-label">Total Papers</div>
    </div>
    <div class="stat-card">
        <div class="stat-number" id="researchPaperCount">0</div>
        <div class="stat-label">Research Papers</div>
    </div>
    <div class="stat-card">
        <div class="stat-number" id="importedPaperCount">0</div>
        <div class="stat-label">Imported Papers</div>
    </div>
</div>

        <div class="section">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                <h3>Your Workspaces</h3>
                <button class="btn" onclick="toggleCreateForm()">+ New Workspace</button>
            </div>

            <div class="create-workspace-form" id="createForm">
                <div class="form-group">
                    <label>Workspace Name</label>
                    <input type="text" id="workspaceName" placeholder="e.g., Deep Learning Research">
                </div>
                <div class="form-group">
                    <label>Description</label>
                    <textarea id="workspaceDesc" rows="3" placeholder="Describe your research project..."></textarea>
                </div>
                <button class="btn" onclick="createWorkspace()">Create Workspace</button>
            </div>

            <div id="workspacesList" class="loading">
                Loading workspaces...
            </div>
        </div>
    </div>

    <script>
        const API_URL = '{{ api_url }}';
    const token = localStorage.getItem('token');
    const user = JSON.parse(localStorage.getItem('user') || '{}');

    // Check if token exists and is valid
    if (!token) {
        window.location.href = '/login';
    } else {
        // Optional: Verify token with backend
        document.getElementById('userName').textContent = user.name || 'Researcher';
        loadWorkspaces();
    }

    function toggleCreateForm() {
        const form = document.getElementById('createForm');
        form.style.display = form.style.display === 'none' ? 'block' : 'none';
    }

    async function loadWorkspaces() {
        try {
            const response = await fetch(`${API_URL}/api/workspaces`, {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });

            if (response.ok) {
                const data = await response.json();
                displayWorkspaces(data.workspaces);
                updateStats(data.workspaces);
            } else if (response.status === 401) {
                // Token expired or invalid
                localStorage.removeItem('token');
                localStorage.removeItem('user');
                window.location.href = '/login';
            } else {
                document.getElementById('workspacesList').innerHTML = '<p>Error loading workspaces</p>';
            }
        } catch (error) {
            document.getElementById('workspacesList').innerHTML = '<p>Network error</p>';
        }
    }

        function displayWorkspaces(workspaces) {
            const container = document.getElementById('workspacesList');
            
            if (workspaces.length === 0) {
                container.innerHTML = '<p style="text-align: center; color: #666;">No workspaces yet. Create your first workspace!</p>';
                return;
            }

            container.className = 'workspaces-grid';
            container.innerHTML = workspaces.map(ws => `
                <div class="workspace-card" onclick="openWorkspace(${ws.id})">
                    <h4>${ws.name}</h4>
                    <p style="color: #666;">${ws.description || 'No description'}</p>
                    <div class="workspace-meta">
                        <span>📄 ${ws.paper_count} papers</span>
                        <span>${new Date(ws.created_at).toLocaleDateString()}</span>
                    </div>
                </div>
            `).join('');
        }

        function updateStats(workspaces) {
            document.getElementById('workspaceCount').textContent = workspaces.length;
            const totalPapers = workspaces.reduce((sum, ws) => sum + ws.paper_count, 0);
            document.getElementById('paperCount').textContent = totalPapers;
        }

        async function createWorkspace() {
            const name = document.getElementById('workspaceName').value;
            const description = document.getElementById('workspaceDesc').value;

            if (!name) {
                alert('Please enter a workspace name');
                return;
            }

            try {
                const response = await fetch(`${API_URL}/api/workspaces`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ name, description })
                });

                if (response.ok) {
                    document.getElementById('workspaceName').value = '';
                    document.getElementById('workspaceDesc').value = '';
                    toggleCreateForm();
                    loadWorkspaces();
                } else {
                    alert('Failed to create workspace');
                }
            } catch (error) {
                alert('Network error');
            }
        }

        function openWorkspace(id) {
            window.location.href = `/workspace/${id}`;
        }

        // Load workspaces on page load
        loadWorkspaces();
    </script>
</body>
</html>
"""

SEARCH_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Search Papers - ResearchHub AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
        }

        .navbar {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .navbar h1 {
            font-size: 1.5rem;
        }

        .navbar-links {
            display: flex;
            gap: 20px;
        }

        .navbar-links a {
            color: white;
            text-decoration: none;
            padding: 8px 15px;
            border-radius: 5px;
            transition: background 0.3s;
        }

        .navbar-links a:hover {
            background: rgba(255,255,255,0.2);
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 20px;
        }

        .search-section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .search-box {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }

        .search-box input {
            flex: 1;
            padding: 15px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1rem;
        }

        .search-box input:focus {
            outline: none;
            border-color: #667eea;
        }

        .btn {
            padding: 15px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
            white-space: nowrap;
        }

        .btn:hover {
            opacity: 0.9;
        }

        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .results {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .paper-card {
            border: 2px solid #e0e0e0;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            transition: border-color 0.3s;
        }

        .paper-card:hover {
            border-color: #667eea;
        }

        .paper-title {
            font-size: 1.2rem;
            color: #667eea;
            font-weight: 600;
            margin-bottom: 10px;
        }

        .paper-authors {
            color: #666;
            margin-bottom: 10px;
            font-size: 0.9rem;
        }

        .paper-abstract {
            color: #333;
            line-height: 1.6;
            margin-bottom: 15px;
        }

        .paper-meta {
            display: flex;
            justify-content: space-between;
            align-items: center;
            color: #666;
            font-size: 0.9rem;
        }

        .import-btn {
            padding: 8px 20px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 0.9rem;
        }

        .import-btn:hover {
            background: #5568d3;
        }

        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }

        .workspace-select {
            padding: 10px;
            border: 2px solid #e0e0e0;
            border-radius: 5px;
            font-size: 0.9rem;
        }
    </style>
</head>
<body>
    <div class="navbar">
        <h1>🔬 ResearchHub AI</h1>
        <div class="navbar-links">
    <a href="/dashboard">Dashboard</a>
    <a href="/search">Search Papers</a>
    <a href="/paper-writer">Write Paper</a>
    <a href="/paper-improver">Improve Paper</a>
    <a href="/ai-tools">AI Tools</a>
    <a href="/upload">Upload PDF</a>
    <a href="/logout">Logout</a>
</div>
    </div>

    <div class="container">
        <div class="search-section">
            <h2 style="margin-bottom: 20px;">Search Research Papers</h2>
            <div class="search-box">
                <input type="text" id="searchQuery" placeholder="Enter keywords (e.g., transformer architecture, machine learning)">
                <button class="btn" onclick="searchPapers()" id="searchBtn">🔍 Search</button>
            </div>
            <p style="color: #666;">Searching arXiv database for academic papers</p>
        </div>

        <div class="results" id="results" style="display: none;">
            <h3 style="margin-bottom: 20px;">Search Results</h3>
            <div id="resultsContainer"></div>
        </div>
    </div>

    <script>
        const API_URL = '{{ api_url }}';
        const token = localStorage.getItem('token');
        let workspaces = [];

        if (!token) {
            window.location.href = '/login';
        }

        // Load workspaces for import
        async function loadWorkspaces() {
            try {
                const response = await fetch(`${API_URL}/api/workspaces`, {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                if (response.ok) {
                    const data = await response.json();
                    workspaces = data.workspaces;
                }
            } catch (error) {
                console.error('Error loading workspaces:', error);
            }
        }

        loadWorkspaces();

        async function searchPapers() {
            const query = document.getElementById('searchQuery').value;
            if (!query) {
                alert('Please enter a search query');
                return;
            }

            const btn = document.getElementById('searchBtn');
            const resultsDiv = document.getElementById('results');
            const container = document.getElementById('resultsContainer');

            btn.disabled = true;
            btn.textContent = '🔍 Searching...';
            resultsDiv.style.display = 'block';
            container.innerHTML = '<div class="loading">Searching papers...</div>';

            try {
                const response = await fetch(
                    `${API_URL}/api/papers/search?query=${encodeURIComponent(query)}&max_results=10`,
                    {
                        headers: { 'Authorization': `Bearer ${token}` }
                    }
                );

                if (response.ok) {
                    const data = await response.json();
                    displayResults(data.papers);
                } else {
                    container.innerHTML = '<p style="text-align: center; color: #c33;">Search failed</p>';
                }
            } catch (error) {
                container.innerHTML = '<p style="text-align: center; color: #c33;">Network error</p>';
            } finally {
                btn.disabled = false;
                btn.textContent = '🔍 Search';
            }
        }

        function displayResults(papers) {
            const container = document.getElementById('resultsContainer');

            if (!papers || papers.length === 0) {
                container.innerHTML = '<p style="text-align: center; color: #666;">No papers found</p>';
                return;
            }

            container.innerHTML = papers.map((paper, index) => `
                <div class="paper-card">
                    <div class="paper-title">${paper.title}</div>
                    <div class="paper-authors">
                        ${Array.isArray(paper.authors) ? paper.authors.join(', ') : 'Unknown authors'}
                    </div>
                    <div class="paper-abstract">
                        ${paper.abstract ? paper.abstract.substring(0, 300) + '...' : 'No abstract available'}
                    </div>
                    <div class="paper-meta">
                        <span>📅 ${paper.publication_date || 'N/A'} | 📚 ${paper.source || 'arXiv'}</span>
                        <div>
                            <select class="workspace-select" id="workspace-${index}">
                                <option value="">Select workspace</option>
                                ${workspaces.map(ws => `<option value="${ws.id}">${ws.name}</option>`).join('')}
                            </select>
                            <button class="import-btn" onclick="importPaper(${index}, ${JSON.stringify(paper).replace(/"/g, '&quot;')})">
                                Import
                            </button>
                        </div>
                    </div>
                </div>
            `).join('');
        }

        async function importPaper(index, paper) {
            const select = document.getElementById(`workspace-${index}`);
            const workspaceId = select.value;

            if (!workspaceId) {
                alert('Please select a workspace');
                return;
            }

            try {
                const response = await fetch(`${API_URL}/api/workspaces/${workspaceId}/papers`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(paper)
                });

                if (response.ok) {
                    alert('Paper imported successfully!');
                } else {
                    alert('Failed to import paper');
                }
            } catch (error) {
                alert('Network error');
            }
        }

        // Allow Enter key to search
        document.getElementById('searchQuery').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                searchPapers();
            }
        });
    </script>
</body>
</html>
"""

WORKSPACE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Workspace - ResearchHub AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
        }

        .navbar {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .navbar h1 {
            font-size: 1.5rem;
        }

        .navbar-links {
            display: flex;
            gap: 20px;
        }

        .navbar-links a {
            color: white;
            text-decoration: none;
            padding: 8px 15px;
            border-radius: 5px;
            transition: background 0.3s;
        }

        .navbar-links a:hover {
            background: rgba(255,255,255,0.2);
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 40px 20px;
            display: grid;
            grid-template-columns: 1fr 400px;
            gap: 20px;
        }

        @media (max-width: 1024px) {
            .container {
                grid-template-columns: 1fr;
            }
        }

        .main-content {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .chat-section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            display: flex;
            flex-direction: column;
            height: calc(100vh - 140px);
        }

        .paper-item {
            border: 2px solid #e0e0e0;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 15px;
        }

        .paper-title {
            font-size: 1.1rem;
            color: #667eea;
            font-weight: 600;
            margin-bottom: 10px;
        }

        .paper-authors {
            color: #666;
            font-size: 0.9rem;
            margin-bottom: 10px;
        }

        .chat-messages {
            flex: 1;
            overflow-y: auto;
            margin-bottom: 20px;
            padding: 20px;
            background: #f9f9f9;
            border-radius: 8px;
        }

        .message {
            margin-bottom: 15px;
            padding: 12px;
            border-radius: 8px;
        }

        .message.user {
            background: #667eea;
            color: white;
            margin-left: 50px;
        }

        .message.ai {
            background: white;
            border: 2px solid #e0e0e0;
            margin-right: 50px;
        }

        .chat-input {
            display: flex;
            gap: 10px;
        }

        .chat-input input {
            flex: 1;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1rem;
        }

        .chat-input input:focus {
            outline: none;
            border-color: #667eea;
        }

        .btn {
            padding: 12px 25px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
        }

        .btn:hover {
            opacity: 0.9;
        }

        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }
        .action-btn {
    padding: 5px 10px;
    border: none;
    border-radius: 5px;
    color: white;
    cursor: pointer;
    font-size: 0.9rem;
    transition: opacity 0.3s;
}

.action-btn:hover {
    opacity: 0.8;
}

.paper-item {
    position: relative;
    padding-right: 100px; /* Make space for action buttons */
}

/* Style for the delete confirmation modal */
.delete-modal {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0,0,0,0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.delete-modal-content {
    background: white;
    padding: 30px;
    border-radius: 10px;
    max-width: 400px;
    text-align: center;
}

.delete-modal-content h3 {
    color: #dc3545;
    margin-bottom: 15px;
}

.delete-modal-content p {
    margin-bottom: 20px;
    color: #666;
}

.delete-modal-buttons {
    display: flex;
    gap: 10px;
    justify-content: center;
}

.delete-btn {
    background: #dc3545;
    color: white;
    border: none;
    padding: 10px 25px;
    border-radius: 5px;
    cursor: pointer;
}

.cancel-btn {
    background: #6c757d;
    color: white;
    border: none;
    padding: 10px 25px;
    border-radius: 5px;
    cursor: pointer;
}
    </style>
</head>
<body>
    <div class="navbar">
        <h1>🔬 ResearchHub AI</h1>
        <div class="navbar-links">
    <a href="/dashboard">Dashboard</a>
    <a href="/search">Search Papers</a>
    <a href="/paper-writer">Write Paper</a>
    <a href="/paper-improver">Improve Paper</a>
    <a href="/ai-tools">AI Tools</a>
    <a href="/upload">Upload PDF</a>
    <a href="/logout">Logout</a>
</div>
    </div>

    <div class="container">
        <div class="main-content">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
            <h2 id="workspaceName">Workspace</h2>
            <button class="btn" onclick="createNewPaper()" style="display: flex; align-items: center; gap: 5px;">
                ✍️ Write New Paper
            </button>
        </div>
        <div id="papersList" class="loading">Loading papers...</div>
    </div>

    <script>
        function createNewPaper() {
            window.location.href = `/paper-editor/${WORKSPACE_ID}`;
        }
    </script>

        <div class="chat-section">
            <h3 style="margin-bottom: 15px;">🤖 AI Assistant</h3>
            <div class="chat-messages" id="chatMessages">
                <div class="message ai">
                    Hi! I'm your AI research assistant. Ask me anything about the papers in this workspace!
                </div>
            </div>
            <div class="chat-input">
                <input type="text" id="chatInput" placeholder="Ask about your papers...">
                <button class="btn" onclick="sendMessage()" id="sendBtn">Send</button>
            </div>
        </div>
    </div>

    <script>
        const API_URL = '{{ api_url }}';
        const WORKSPACE_ID = {{ workspace_id }};
        const token = localStorage.getItem('token');

        if (!token) {
            window.location.href = '/login';
        }

        async function loadPapers() {
    try {
        const response = await fetch(`${API_URL}/api/workspaces/${WORKSPACE_ID}/papers`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (response.ok) {
            const data = await response.json();
            displayPapers(data.papers);
        } else if (response.status === 401) {
            localStorage.removeItem('token');
            window.location.href = '/login';
        } else {
            document.getElementById('papersList').innerHTML = '<p style="text-align: center; color: #c33;">Error loading papers</p>';
        }
    } catch (error) {
        console.error('Error loading papers:', error);
        document.getElementById('papersList').innerHTML = '<p style="text-align: center; color: #c33;">Network error</p>';
    }
}

        

function displayPapers(papers) {
    const container = document.getElementById('papersList');

    if (papers.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #666;">No papers in this workspace yet. Search for papers or write your own!</p>';
        return;
    }

    container.innerHTML = papers.map(paper => {
        if (paper.paper_type === 'research') {
            // Research paper (user-written)
            const authors = paper.authors ? JSON.parse(paper.authors).map(a => a.name).join(', ') : 'You';
            const status = paper.status || 'draft';
            const statusColor = status === 'published' ? '#4CAF50' : '#FF9800';
            
            return `
                <div class="paper-item" style="border-left: 4px solid #667eea; cursor: pointer;" onclick="openResearchPaper(${paper.id})">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                        <div class="paper-title">📝 ${paper.title}</div>
                        <span style="background: ${statusColor}; color: white; padding: 3px 10px; border-radius: 12px; font-size: 0.8rem;">
                            ${status}
                        </span>
                    </div>
                    <div class="paper-authors">${authors}</div>
                    <div style="color: #666; font-size: 0.9rem; margin-bottom: 10px;">
                        ${paper.abstract ? paper.abstract.substring(0, 150) + '...' : 'No abstract'}
                    </div>
                    <div style="display: flex; justify-content: space-between; color: #666; font-size: 0.9rem;">
                        <span>✍️ Research Paper</span>
                        <span>📅 ${new Date(paper.updated_at || paper.created_at).toLocaleDateString()}</span>
                    </div>
                </div>
            `;
        } else {
            // Imported paper
            const authors = paper.authors ? JSON.parse(paper.authors).join(', ') : 'Unknown';
            
            return `
                <div class="paper-item">
                    <div class="paper-title">📄 ${paper.title}</div>
                    <div class="paper-authors">${authors}</div>
                    <div style="color: #666; font-size: 0.9rem; margin-bottom: 10px;">
                        ${paper.abstract ? paper.abstract.substring(0, 150) + '...' : 'No abstract available'}
                    </div>
                    <div style="display: flex; justify-content: space-between; color: #666; font-size: 0.9rem;">
                        <span>📚 ${paper.source || 'Unknown'}</span>
                        <span>📅 ${paper.publication_date || new Date(paper.created_at).toLocaleDateString()}</span>
                    </div>
                </div>
            `;
        }
    }).join('');
}

function displayPapers(papers) {
    const container = document.getElementById('papersList');

    if (papers.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #666;">No papers in this workspace yet. Search for papers or write your own!</p>';
        return;
    }

    container.innerHTML = papers.map(paper => {
        if (paper.paper_type === 'research') {
            // Research paper (user-written)
            const authors = paper.authors ? JSON.parse(paper.authors).map(a => a.name).join(', ') : 'You';
            const status = paper.status || 'draft';
            const statusColor = status === 'published' ? '#4CAF50' : '#FF9800';
            
            return `
                <div class="paper-item" style="border-left: 4px solid #667eea; position: relative;">
                    <div style="position: absolute; top: 10px; right: 10px; display: flex; gap: 5px;">
                        <button onclick="editResearchPaper(${paper.id})" class="action-btn" style="background: #667eea;" title="Edit">✏️</button>
                        <button onclick="deleteResearchPaper(${paper.id}, '${paper.title.replace(/'/g, "\\'")}')" class="action-btn" style="background: #dc3545;" title="Delete">🗑️</button>
                    </div>
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; padding-right: 80px;">
                        <div class="paper-title" onclick="openResearchPaper(${paper.id})" style="cursor: pointer;">📝 ${paper.title}</div>
                        <span style="background: ${statusColor}; color: white; padding: 3px 10px; border-radius: 12px; font-size: 0.8rem;">
                            ${status}
                        </span>
                    </div>
                    <div class="paper-authors">${authors}</div>
                    <div style="color: #666; font-size: 0.9rem; margin-bottom: 10px;">
                        ${paper.abstract ? paper.abstract.substring(0, 150) + '...' : 'No abstract'}
                    </div>
                    <div style="display: flex; justify-content: space-between; color: #666; font-size: 0.9rem;">
                        <span>✍️ Research Paper</span>
                        <span>📅 ${new Date(paper.updated_at || paper.created_at).toLocaleDateString()}</span>
                    </div>
                </div>
            `;
        } else {
            // Imported paper
            const authors = paper.authors ? JSON.parse(paper.authors).join(', ') : 'Unknown';
            
            return `
                <div class="paper-item" style="position: relative;">
                    ${paper.source === 'Upload' ? `
                        <div style="position: absolute; top: 10px; right: 10px;">
                            <button onclick="deleteImportedPaper(${paper.id}, '${paper.title.replace(/'/g, "\\'")}')" class="action-btn" style="background: #dc3545;" title="Delete">🗑️</button>
                        </div>
                    ` : ''}
                    <div class="paper-title">📄 ${paper.title}</div>
                    <div class="paper-authors">${authors}</div>
                    <div style="color: #666; font-size: 0.9rem; margin-bottom: 10px;">
                        ${paper.abstract ? paper.abstract.substring(0, 150) + '...' : 'No abstract available'}
                    </div>
                    <div style="display: flex; justify-content: space-between; color: #666; font-size: 0.9rem;">
                        <span>📚 ${paper.source || 'Unknown'}</span>
                        <span>📅 ${paper.publication_date || new Date(paper.created_at).toLocaleDateString()}</span>
                    </div>
                </div>
            `;
        }
    }).join('');
}

// Function to edit research paper
function editResearchPaper(paperId) {
    window.location.href = `/paper-editor/${WORKSPACE_ID}/${paperId}`;
}

// Function to open research paper (for clicking on title)
function openResearchPaper(paperId) {
    window.location.href = `/paper-editor/${WORKSPACE_ID}/${paperId}`;
}
function showNotification(message, type) {
        let notification = document.getElementById('notification');
        if (!notification) {
            notification = document.createElement('div');
            notification.id = 'notification';
            document.body.appendChild(notification);
        }

        notification.style.backgroundColor = type === 'success' ? '#4CAF50' : '#f44336';
        notification.textContent = message;
        notification.style.opacity = '1';

        setTimeout(() => {
            notification.style.opacity = '0';
        }, 3000);
    }

// Function to delete research paper
async function deleteResearchPaper(paperId, paperTitle) {
    if (!confirm(`Are you sure you want to delete "${paperTitle}"? This action cannot be undone.`)) {
        return;
    }

    try {
        const response = await fetch(`${API_URL}/api/research-papers/${paperId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (response.ok) {
            showNotification('Paper deleted successfully', 'success');
            // Reload the papers list
            loadPapers();
        } else {
            const data = await response.json();
            showNotification(data.message || 'Failed to delete paper', 'error');
        }
    } catch (error) {
        console.error('Error deleting paper:', error);
        showNotification('Network error while deleting', 'error');
    }
}

// Function to delete imported paper (if you want to add this too)
async function deleteImportedPaper(paperId, paperTitle) {
    if (!confirm(`Are you sure you want to delete "${paperTitle}"? This action cannot be undone.`)) {
        return;
    }

    try {
        const response = await fetch(`${API_URL}/api/papers/${paperId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (response.ok) {
            showNotification('Paper deleted successfully', 'success');
            loadPapers();
        } else {
            const data = await response.json();
            showNotification(data.message || 'Failed to delete paper', 'error');
        }
    } catch (error) {
        console.error('Error deleting paper:', error);
        showNotification('Network error while deleting', 'error');
    }
}

// Add function to open research paper
function openResearchPaper(paperId) {
    window.location.href = `/paper-editor/${WORKSPACE_ID}/${paperId}`;
}
        async function sendMessage() {
            const input = document.getElementById('chatInput');
            const message = input.value.trim();

            if (!message) return;

            const messagesDiv = document.getElementById('chatMessages');
            const btn = document.getElementById('sendBtn');

            // Add user message
            messagesDiv.innerHTML += `<div class="message user">${message}</div>`;
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
            input.value = '';
            btn.disabled = true;
            btn.textContent = 'Thinking...';

            // Add loading indicator
            messagesDiv.innerHTML += `<div class="message ai" id="thinking">🤔 Analyzing your papers...</div>`;
            messagesDiv.scrollTop = messagesDiv.scrollHeight;

            try {
                const response = await fetch(`${API_URL}/api/workspaces/${WORKSPACE_ID}/chat`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ message })
                });

                const thinkingMsg = document.getElementById('thinking');
                if (thinkingMsg) thinkingMsg.remove();

                if (response.ok) {
                    const data = await response.json();
                    messagesDiv.innerHTML += `<div class="message ai">${data.response}</div>`;
                } else {
                    messagesDiv.innerHTML += `<div class="message ai">Sorry, I encountered an error. Please try again.</div>`;
                }
            } catch (error) {
                const thinkingMsg = document.getElementById('thinking');
                if (thinkingMsg) thinkingMsg.remove();
                messagesDiv.innerHTML += `<div class="message ai">Network error. Please check your connection.</div>`;
            } finally {
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
                btn.disabled = false;
                btn.textContent = 'Send';
            }
        }

        // Allow Enter key to send
        document.getElementById('chatInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });

        loadPapers();
    </script>
</body>
</html>
"""

AI_TOOLS_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Tools - ResearchHub AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
        }

        .navbar {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .navbar h1 {
            font-size: 1.5rem;
        }

        .navbar-links {
            display: flex;
            gap: 20px;
        }

        .navbar-links a {
            color: white;
            text-decoration: none;
            padding: 8px 15px;
            border-radius: 5px;
            transition: background 0.3s;
        }

        .navbar-links a:hover {
            background: rgba(255,255,255,0.2);
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 20px;
        }

        .tools-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 30px;
            margin-bottom: 40px;
        }

        .tool-card {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.3s;
        }

        .tool-card:hover {
            transform: translateY(-5px);
        }

        .tool-icon {
            font-size: 3rem;
            margin-bottom: 15px;
        }

        .tool-card h3 {
            color: #667eea;
            margin-bottom: 15px;
        }

        .tool-card p {
            color: #666;
            margin-bottom: 20px;
        }

        .btn {
            padding: 12px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
        }

        .btn:hover {
            opacity: 0.9;
        }

        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            z-index: 1000;
            overflow-y: auto;
        }

        .modal-content {
            background: white;
            max-width: 800px;
            margin: 50px auto;
            padding: 40px;
            border-radius: 10px;
        }

        .close {
            float: right;
            font-size: 28px;
            font-weight: bold;
            cursor: pointer;
            color: #999;
        }

        .close:hover {
            color: #333;
        }

        .result-box {
            background: #f9f9f9;
            padding: 20px;
            border-radius: 8px;
            margin-top: 20px;
            white-space: pre-wrap;
            max-height: 500px;
            overflow-y: auto;
        }

        .workspace-select {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1rem;
            margin-bottom: 20px;
        }

        .loading {
            text-align: center;
            padding: 20px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="navbar">
        <h1>🔬 ResearchHub AI</h1>
        <div class="navbar-links">
    <a href="/dashboard">Dashboard</a>
    <a href="/search">Search Papers</a>
    <a href="/paper-writer">Write Paper</a>
    <a href="/paper-improver">Improve Paper</a>
    <a href="/ai-tools">AI Tools</a>
    <a href="/upload">Upload PDF</a>
    <a href="/logout">Logout</a>
</div>
    </div>

    <div class="container">
        <h2 style="margin-bottom: 30px;">AI Analysis Tools</h2>

        <div class="tools-grid">
            <div class="tool-card">
                <div class="tool-icon">📝</div>
                <h3>Generate Summaries</h3>
                <p>Create concise summaries of your research papers automatically</p>
                <button class="btn" onclick="openTool('summaries')">Generate</button>
            </div>

            <div class="tool-card">
                <div class="tool-icon">💡</div>
                <h3>Extract Insights</h3>
                <p>Identify key insights, trends, and patterns across papers</p>
                <button class="btn" onclick="openTool('insights')">Extract</button>
            </div>

            <div class="tool-card">
                <div class="tool-icon">📚</div>
                <h3>Literature Review</h3>
                <p>Generate comprehensive literature reviews automatically</p>
                <button class="btn" onclick="openTool('review')">Generate</button>
            </div>
        </div>
    </div>

    <!-- Modal -->
    <div id="toolModal" class="modal">
        <div class="modal-content">
            <span class="close" onclick="closeModal()">&times;</span>
            <h2 id="modalTitle">AI Tool</h2>
            
            <div id="modalContent">
                <p>Select a workspace:</p>
                <select id="workspaceSelect" class="workspace-select">
                    <option value="">Loading workspaces...</option>
                </select>
                
                <button class="btn" onclick="runTool()" id="runBtn">Run Analysis</button>
                
                <div id="resultBox" style="display: none;">
                    <h3 style="margin-top: 30px; margin-bottom: 15px;">Results:</h3>
                    <div class="result-box" id="results"></div>
                </div>
            </div>
        </div>
    </div>

    <script>
        const API_URL = '{{ api_url }}';
        const token = localStorage.getItem('token');
        let currentTool = '';
        let workspaces = [];

        if (!token) {
            window.location.href = '/login';
        }

        async function loadWorkspaces() {
    try {
        const response = await fetch(`${API_URL}/api/workspaces`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (response.ok) {
            const data = await response.json();
            displayWorkspaces(data.workspaces);
            
            // Update stats with paper counts from each workspace
            const totalImportedPapers = data.workspaces.reduce((sum, ws) => sum + (ws.imported_paper_count || 0), 0);
            const totalResearchPapers = data.workspaces.reduce((sum, ws) => sum + (ws.research_paper_count || 0), 0);
            
            document.getElementById('workspaceCount').textContent = data.workspaces.length;
            document.getElementById('paperCount').textContent = totalImportedPapers + totalResearchPapers;
            document.getElementById('researchPaperCount').textContent = totalResearchPapers;
            document.getElementById('importedPaperCount').textContent = totalImportedPapers;
        }
    } catch (error) {
        console.error('Error loading workspaces:', error);
    }
}

        function openTool(tool) {
            currentTool = tool;
            const modal = document.getElementById('toolModal');
            const title = document.getElementById('modalTitle');
            const resultBox = document.getElementById('resultBox');
            
            resultBox.style.display = 'none';
            
            const titles = {
                'summaries': '📝 Generate Summaries',
                'insights': '💡 Extract Insights',
                'review': '📚 Generate Literature Review'
            };
            
            title.textContent = titles[tool];
            modal.style.display = 'block';
            loadWorkspaces();
        }

        function closeModal() {
            document.getElementById('toolModal').style.display = 'none';
        }

        async function runTool() {
            const workspaceId = document.getElementById('workspaceSelect').value;
            if (!workspaceId) {
                alert('Please select a workspace');
                return;
            }

            const btn = document.getElementById('runBtn');
            const resultBox = document.getElementById('resultBox');
            const results = document.getElementById('results');

            btn.disabled = true;
            btn.textContent = 'Analyzing...';
            resultBox.style.display = 'block';
            results.innerHTML = '<div class="loading">🤔 AI is analyzing your papers...</div>';

            try {
                // Get papers from workspace
                const papersResponse = await fetch(`${API_URL}/api/workspaces/${workspaceId}/papers`, {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                
                const papersData = await papersResponse.json();
                const paperIds = papersData.papers.map(p => p.id);

                if (paperIds.length === 0) {
                    results.innerHTML = 'No papers found in this workspace';
                    btn.disabled = false;
                    btn.textContent = 'Run Analysis';
                    return;
                }

                // Call appropriate API
                const endpoint = currentTool === 'summaries' ? 'summarize' : 
                               currentTool === 'insights' ? 'insights' : 'review';

                const response = await fetch(`${API_URL}/api/analysis/${endpoint}`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ paper_ids: paperIds, workspace_id: parseInt(workspaceId) })
                });

                if (response.ok) {
                    const data = await response.json();
                    
                    if (currentTool === 'summaries') {
                        results.innerHTML = data.summaries.map(s => 
                            `<h4 style="color: #667eea; margin-top: 20px;">${s.title}</h4><p>${s.summary}</p>`
                        ).join('');
                    } else if (currentTool === 'insights') {
                        results.textContent = data.insights;
                    } else {
                        results.textContent = data.review;
                    }
                } else {
                    results.innerHTML = 'Error: Failed to generate analysis';
                }
            } catch (error) {
                results.innerHTML = 'Error: Network error';
            } finally {
                btn.disabled = false;
                btn.textContent = 'Run Analysis';
            }
        }

        // Close modal on outside click
        window.onclick = function(event) {
            const modal = document.getElementById('toolModal');
            if (event.target == modal) {
                closeModal();
            }
        }
    </script>
</body>
</html>
"""

UPLOAD_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Upload PDF - ResearchHub AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
        }

        .navbar {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .navbar h1 {
            font-size: 1.5rem;
        }

        .navbar-links {
            display: flex;
            gap: 20px;
        }

        .navbar-links a {
            color: white;
            text-decoration: none;
            padding: 8px 15px;
            border-radius: 5px;
            transition: background 0.3s;
        }

        .navbar-links a:hover {
            background: rgba(255,255,255,0.2);
        }

        .container {
            max-width: 800px;
            margin: 0 auto;
            padding: 40px 20px;
        }

        .upload-section {
            background: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }

        .upload-area {
            border: 3px dashed #667eea;
            border-radius: 10px;
            padding: 60px 20px;
            margin: 30px 0;
            cursor: pointer;
            transition: background 0.3s;
        }

        .upload-area:hover {
            background: #f9f9ff;
        }

        .upload-area.drag-over {
            background: #f0f0ff;
            border-color: #5568d3;
        }

        .upload-icon {
            font-size: 4rem;
            margin-bottom: 20px;
        }

        input[type="file"] {
            display: none;
        }

        .workspace-select {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1rem;
            margin-bottom: 20px;
        }

        .btn {
            padding: 15px 40px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
        }

        .btn:hover {
            opacity: 0.9;
        }

        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .file-info {
            background: #f9f9f9;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            text-align: left;
        }

        .success {
            background: #efe;
            color: #3c3;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            display: none;
        }

        .error {
            background: #fee;
            color: #c33;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            display: none;
        }
    </style>
</head>
<body>
    <div class="navbar">
        <h1>🔬 ResearchHub AI</h1>
        <div class="navbar-links">
    <a href="/dashboard">Dashboard</a>
    <a href="/search">Search Papers</a>
    <a href="/paper-writer">Write Paper</a>
    <a href="/paper-improver">Improve Paper</a>
    <a href="/ai-tools">AI Tools</a>
    <a href="/upload">Upload PDF</a>
    <a href="/logout">Logout</a>
</div>
    </div>

    <div class="container">
        <div class="upload-section">
            <h2 style="margin-bottom: 20px;">📄 Upload Research Paper</h2>
            <p style="color: #666; margin-bottom: 30px;">Upload a PDF file to add it to your workspace</p>

            <div id="success" class="success"></div>
            <div id="error" class="error"></div>

            <select id="workspaceSelect" class="workspace-select">
                <option value="">Select workspace...</option>
            </select>

            <div class="upload-area" id="uploadArea">
                <div class="upload-icon">📁</div>
                <h3 style="margin-bottom: 10px;">Drop PDF file here</h3>
                <p style="color: #666; margin-bottom: 20px;">or</p>
                <button class="btn" onclick="document.getElementById('fileInput').click()">
                    Browse Files
                </button>
                <input type="file" id="fileInput" accept=".pdf" onchange="handleFile(this.files[0])">
            </div>

            <div id="fileInfo" class="file-info" style="display: none;">
                <h4 style="margin-bottom: 10px;">Selected File:</h4>
                <p id="fileName"></p>
                <button class="btn" onclick="uploadFile()" id="uploadBtn" style="margin-top: 15px;">
                    Upload to Workspace
                </button>
            </div>
        </div>
    </div>

    <script>
        const API_URL = '{{ api_url }}';
        const token = localStorage.getItem('token');
        let selectedFile = null;

        if (!token) {
            window.location.href = '/login';
        }

        async function loadWorkspaces() {
            try {
                const response = await fetch(`${API_URL}/api/workspaces`, {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                
                if (response.ok) {
                    const data = await response.json();
                    const select = document.getElementById('workspaceSelect');
                    select.innerHTML = '<option value="">Select workspace...</option>' +
                        data.workspaces.map(ws => 
                            `<option value="${ws.id}">${ws.name}</option>`
                        ).join('');
                }
            } catch (error) {
                console.error('Error loading workspaces:', error);
            }
        }

        loadWorkspaces();

        // Drag and drop
        const uploadArea = document.getElementById('uploadArea');

        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('drag-over');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('drag-over');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('drag-over');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFile(files[0]);
            }
        });

        function handleFile(file) {
            if (!file) return;

            if (file.type !== 'application/pdf') {
                showError('Please select a PDF file');
                return;
            }

            selectedFile = file;
            document.getElementById('fileInfo').style.display = 'block';
            document.getElementById('fileName').textContent = `${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)`;
        }

        async function uploadFile() {
            const workspaceId = document.getElementById('workspaceSelect').value;
            
            if (!workspaceId) {
                showError('Please select a workspace');
                return;
            }

            if (!selectedFile) {
                showError('Please select a file');
                return;
            }

            const btn = document.getElementById('uploadBtn');
            btn.disabled = true;
            btn.textContent = 'Uploading...';

            const formData = new FormData();
            formData.append('file', selectedFile);
            formData.append('workspace_id', workspaceId);

            try {
                const response = await fetch(`${API_URL}/api/papers/upload`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`
                    },
                    body: formData
                });

                if (response.ok) {
                    const data = await response.json();
                    showSuccess(`PDF uploaded successfully! Title: ${data.title}`);
                    
                    // Reset
                    selectedFile = null;
                    document.getElementById('fileInfo').style.display = 'none';
                    document.getElementById('fileInput').value = '';
                } else {
                    showError('Failed to upload PDF');
                }
            } catch (error) {
                showError('Network error');
            } finally {
                btn.disabled = false;
                btn.textContent = 'Upload to Workspace';
            }
        }

        function showSuccess(message) {
            const div = document.getElementById('success');
            div.textContent = message;
            div.style.display = 'block';
            setTimeout(() => div.style.display = 'none', 5000);
        }

        function showError(message) {
            const div = document.getElementById('error');
            div.textContent = message;
            div.style.display = 'block';
            setTimeout(() => div.style.display = 'none', 5000);
        }
    </script>
</body>
</html>
"""

# ======================= RUN APPLICATION =======================

if __name__ == '__main__':
    print("=" * 60)
    print("ResearchHub AI Frontend (Template Server)")
    print("=" * 60)
    print(f"Backend API URL: {BACKEND_API_URL}")
    print("=" * 60)
    print("\nStarting server on http://0.0.0.0:3000")
    print("Press CTRL+C to quit\n")
    
    app.run(host='0.0.0.0', port=3000, debug=True)
