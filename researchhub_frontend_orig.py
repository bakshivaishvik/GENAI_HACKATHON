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
    </style>
</head>
<body>
    <div class="navbar">
        <h1>🔬 ResearchHub AI</h1>
        <div class="navbar-links">
            <a href="/dashboard">Dashboard</a>
            <a href="/search">Search Papers</a>
            <a href="/ai-tools">AI Tools</a>
            <a href="/upload">Upload PDF</a>
            <a href="/logout">Logout</a>
        </div>
    </div>

    <div class="container">
        <div class="main-content">
            <h2 style="margin-bottom: 20px;" id="workspaceName">Workspace</h2>
            <div id="papersList" class="loading">Loading papers...</div>
        </div>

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
                } else {
                    document.getElementById('papersList').innerHTML = '<p>Error loading papers</p>';
                }
            } catch (error) {
                document.getElementById('papersList').innerHTML = '<p>Network error</p>';
            }
        }

        function displayPapers(papers) {
            const container = document.getElementById('papersList');

            if (papers.length === 0) {
                container.innerHTML = '<p style="text-align: center; color: #666;">No papers in this workspace yet.</p>';
                return;
            }

            container.innerHTML = papers.map(paper => {
                const authors = JSON.parse(paper.authors || '[]');
                return `
                    <div class="paper-item">
                        <div class="paper-title">${paper.title}</div>
                        <div class="paper-authors">${authors.join(', ') || 'Unknown authors'}</div>
                        <div style="color: #666; font-size: 0.9rem; margin-top: 10px;">
                            📅 ${paper.publication_date || 'N/A'} | 📚 ${paper.source || 'Unknown'}
                        </div>
                    </div>
                `;
            }).join('');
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
                    workspaces = data.workspaces.filter(ws => ws.paper_count > 0);
                    
                    const select = document.getElementById('workspaceSelect');
                    if (workspaces.length === 0) {
                        select.innerHTML = '<option value="">No workspaces with papers</option>';
                    } else {
                        select.innerHTML = workspaces.map(ws => 
                            `<option value="${ws.id}">${ws.name} (${ws.paper_count} papers)</option>`
                        ).join('');
                    }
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
