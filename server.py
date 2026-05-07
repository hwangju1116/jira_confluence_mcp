from fastmcp import FastMCP
import os
from jira import JIRA
import requests
from requests.auth import HTTPBasicAuth

# Initialize FastMCP server
mcp = FastMCP("Atlassian MCP Server (Jira & Confluence)")

# .env 파일 로드 (로컬 테스트용)
from dotenv import load_dotenv
load_dotenv()

# Initialize Jira Client
jira_url = os.environ.get("JIRA_URL")
jira_email = os.environ.get("JIRA_EMAIL")
jira_api_token = os.environ.get("JIRA_API_TOKEN")

jira_client = None
if jira_url and jira_email and jira_api_token:
    jira_client = JIRA(server=jira_url, basic_auth=(jira_email, jira_api_token))

def get_confluence_client():
    """Confluence API 호출을 위한 URL과 인증 정보를 반환합니다."""
    url = os.environ.get("JIRA_URL") # 보통 Jira와 같은 도메인을 사용합니다.
    email = os.environ.get("JIRA_EMAIL")
    token = os.environ.get("JIRA_API_TOKEN")
    if url and email and token:
        # Confluence Cloud API는 보통 /wiki/rest/api 경로를 사용합니다.
        api_url = url.rstrip('/') + "/wiki/rest/api"
        return api_url, HTTPBasicAuth(email, token)
    return None, None

# --- Confluence 도구 ---

@mcp.tool()
def get_confluence_page(page_id: str) -> str:
    """Get content of a Confluence page.
    
    Args:
        page_id: The ID of the Confluence page (e.g., '123456').
    """
    api_url, auth = get_confluence_client()
    if not api_url:
        return "Error: Confluence credentials are not set."
        
    url = f"{api_url}/content/{page_id}?expand=body.storage"
    try:
        response = requests.get(url, auth=auth)
        if response.status_code == 200:
            data = response.json()
            title = data.get("title")
            body = data.get("body", {}).get("storage", {}).get("value", "")
            # HTML 태그가 포함된 상태로 반환됩니다. Gemini는 이를 잘 읽을 수 있습니다.
            return f"Title: {title}\n\nContent:\n{body}"
        else:
            return f"Error: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Error fetching Confluence page: {str(e)}"

@mcp.tool()
def search_confluence(query: str) -> str:
    """Search for Confluence pages using CQL (Confluence Query Language).
    
    Args:
        query: The search query (e.g., 'camera plan').
    """
    api_url, auth = get_confluence_client()
    if not api_url:
        return "Error: Confluence credentials are not set."
        
    # 단순 텍스트 검색을 위한 CQL
    url = f"{api_url}/content/search?cql=text ~ \"{query}\""
    try:
        response = requests.get(url, auth=auth)
        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])
            if not results:
                return "No pages found."
            
            formatted_results = []
            for page in results:
                formatted_results.append(f"Title: {page['title']} (ID: {page['id']})")
            return "\n".join(formatted_results)
        else:
            return f"Error: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Error searching Confluence: {str(e)}"

@mcp.tool()
def create_confluence_page(space_key: str, title: str, content: str) -> str:
    """Create a new Confluence page.
    
    Args:
        space_key: The space key where the page will be created (e.g., 'DS').
        title: The title of the page.
        content: The content of the page in storage format (HTML).
    """
    api_url, auth = get_confluence_client()
    if not api_url:
        return "Error: Confluence credentials are not set."
        
    url = f"{api_url}/content"
    payload = {
        "title": title,
        "type": "page",
        "space": {"key": space_key},
        "body": {
            "storage": {
                "value": content,
                "representation": "storage"
            }
        }
    }
    try:
        response = requests.post(url, auth=auth, json=payload)
        if response.status_code in [200, 201]:
            data = response.json()
            return f"Page created successfully. ID: {data['id']}"
        else:
            return f"Error: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Error creating Confluence page: {str(e)}"

@mcp.tool()
def list_confluence_spaces() -> str:
    """List all Confluence spaces.
    
    Returns a list of space names and their keys.
    """
    api_url, auth = get_confluence_client()
    if not api_url:
        return "Error: Confluence credentials are not set."
        
    url = f"{api_url}/space"
    try:
        response = requests.get(url, auth=auth)
        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])
            if not results:
                return "No spaces found."
            
            formatted_results = []
            for space in results:
                formatted_results.append(f"Name: {space['name']} (Key: {space['key']})")
            return "\n".join(formatted_results)
        else:
            return f"Error: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Error listing Confluence spaces: {str(e)}"

# --- Jira 도구 ---

@mcp.tool()
def list_jira_projects() -> str:
    """List all Jira projects.
    
    Returns a list of project names and their keys.
    """
    if not jira_client:
        return "Error: Jira credentials are not set."
        
    try:
        projects = jira_client.projects()
        if not projects:
            return "No projects found."
            
        formatted_results = []
        for project in projects:
            formatted_results.append(f"Name: {project.name} (Key: {project.key})")
        return "\n".join(formatted_results)
    except Exception as e:
        return f"Error listing Jira projects: {str(e)}"

@mcp.tool()
def search_jira_issues(jql: str) -> str:
    """Search for Jira issues using JQL (Jira Query Language).
    
    Args:
        jql: The JQL query string (e.g., 'project = PROJ AND status = Open').
    """
    if not jira_client:
        return "Error: Jira credentials are not set."
        
    try:
        issues = jira_client.search_issues(jql, maxResults=5)
        if not issues:
            return "No issues found."
            
        results = []
        for issue in issues:
            results.append(f"[{issue.key}] {issue.fields.summary} (Status: {issue.fields.status.name})")
        return "\n".join(results)
    except Exception as e:
        return f"Error searching Jira: {str(e)}"

@mcp.tool()
def get_jira_issue(issue_key: str) -> str:
    """Get details of a specific Jira issue.
    
    Args:
        issue_key: The Jira issue key (e.g., PROJ-123).
    """
    if not jira_client:
        return "Error: Jira credentials are not set."
        
    try:
        issue = jira_client.issue(issue_key)
        summary = issue.fields.summary
        description = issue.fields.description or "No description"
        status = issue.fields.status.name
        return f"Key: {issue_key}\nSummary: {summary}\nStatus: {status}\nDescription: {description}"
    except Exception as e:
        return f"Error fetching Jira issue: {str(e)}"

@mcp.tool()
def create_jira_issue(project_key: str, summary: str, description: str, issue_type: str = "Task") -> str:
    """Create a new Jira issue.
    
    Args:
        project_key: The Jira project key (e.g., PROJ).
        summary: The title of the issue.
        description: The detailed description.
        issue_type: The type of issue (default 'Task').
    """
    if not jira_client:
        return "Error: Jira credentials are not set."
        
    try:
        issue_dict = {
            'project': {'key': project_key},
            'summary': summary,
            'description': description,
            'issuetype': {'name': issue_type},
        }
        new_issue = jira_client.create_issue(fields=issue_dict)
        return f"Issue created successfully. Key: {new_issue.key}"
    except Exception as e:
        return f"Error creating Jira issue: {str(e)}"

if __name__ == "__main__":
    # Run the server over streamable-http as required by Gemini Enterprise
    port = int(os.environ.get("PORT", 8080))
    mcp.run(transport="streamable-http", host="0.0.0.0", port=port)
