# Test script (save as test_api.py)
import requests
import json

BASE_URL = "http://localhost:8000"

# 1. Register a user
register_data = {
    "email": "test@example.com",
    "password": "testpassword123"
}
register_response = requests.post(
    f"{BASE_URL}/api/register",
    json=register_data
)
print("Register:", register_response.status_code, register_response.json())

# 2. Login to get token
login_response = requests.post(
    f"{BASE_URL}/api/login",
    json=register_data
)
print("Login:", login_response.status_code)

if login_response.status_code == 200:
    token = login_response.json()['access_token']
    
    # 3. Create a workspace (with token)
    workspace_data = {"name": "My Research Workspace"}
    workspace_response = requests.post(
        f"{BASE_URL}/api/workspaces",
        json=workspace_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    print("Create workspace:", workspace_response.status_code, workspace_response.json())
    
    # 4. Get workspaces (with token)
    get_workspaces_response = requests.get(
        f"{BASE_URL}/api/workspaces",
        headers={"Authorization": f"Bearer {token}"}
    )
    print("Get workspaces:", get_workspaces_response.status_code, get_workspaces_response.json())