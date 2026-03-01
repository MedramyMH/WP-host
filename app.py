import os
import shutil
import subprocess
from flask import Flask, request, render_template_string, redirect, url_for
from core.sqlite_setup import SQLiteManager
from core.utils import print_info, print_success

app = Flask(__name__)

# Define paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_WP = os.path.join(BASE_DIR, 'original_wordpress')
PROJECTS_DIR = os.path.join(BASE_DIR, 'projects')

# Ensure projects directory exists
os.makedirs(PROJECTS_DIR, exist_ok=True)

# HTML Template for the simple UI
HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>WP Cloud Builder</title>
    <style>
        body { font-family: sans-serif; max-width: 800px; margin: 50px auto; line-height: 1.6; }
        input[type="text"] { padding: 10px; width: 300px; }
        input[type="submit"] { padding: 10px 20px; background: #0073aa; color: white; border: none; cursor: pointer; }
        .success { color: green; }
        .error { color: red; }
        .project-list { margin-top: 20px; }
        .project-item { padding: 10px; background: #f9f9f9; margin-bottom: 5px; border-left: 4px solid #0073aa; }
    </style>
</head>
<body>
    <h1>WordPress Cloud Builder</h1>
    <p>Create a new portable WordPress site from the core source.</p>
    
    {% if message %}
        <p class="{{ message_type }}">{{ message }}</p>
    {% endif %}

    <form method="POST">
        <input type="text" name="project_name" placeholder="Enter Project Name (e.g., my-shop)" required>
        <input type="submit" value="Create Project">
    </form>

    <div class="project-list">
        <h3>Active Projects:</h3>
        {% for project in projects %}
        <div class="project-item">
            <strong>{{ project.name }}</strong> - 
            <a href="/site/{{ project.name }}" target="_blank">Open Site</a>
        </div>
        {% endfor %}
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    message = ""
    message_type = ""
    
    if request.method == "POST":
        project_name = request.form.get("project_name").strip().replace(" ", "_")
        
        if not project_name:
            message = "Project name cannot be empty."
            message_type = "error"
        else:
            target_path = os.path.join(PROJECTS_DIR, project_name)
            
            if os.path.exists(target_path):
                message = f"Project '{project_name}' already exists."
                message_type = "error"
            else:
                try:
                    # 1. Copy Original WordPress to new folder
                    print_info(f"Copying WordPress to {target_path}...")
                    shutil.copytree(ORIGINAL_WP, target_path)
                    
                    # 2. Setup SQLite
                    sqlite_mgr = SQLiteManager(target_path)
                    sqlite_mgr.setup()
                    
                    # 3. Create wp-config.php
                    config_src = os.path.join(BASE_DIR, 'templates', 'wp-config.php')
                    config_dst = os.path.join(target_path, 'wp-config.php')
                    if os.path.exists(config_dst): 
                        os.remove(config_dst)
                    shutil.copy(config_src, config_dst)
                    
                    message = f"Project '{project_name}' created successfully!"
                    message_type = "success"
                except Exception as e:
                    message = f"Error: {str(e)}"
                    message_type = "error"

    # List existing projects
    projects = []
    if os.path.exists(PROJECTS_DIR):
        for name in os.listdir(PROJECTS_DIR):
            if os.path.isdir(os.path.join(PROJECTS_DIR, name)):
                projects.append({"name": name})

    return render_template_string(HTML_TEMPLATE, projects=projects, message=message, message_type=message_type)

# Route to serve the actual WordPress site
@app.route("/site/<project_name>/")
@app.route("/site/<project_name>/<path:subpath>")
def serve_project(project_name, subpath=""):
    # This is a proxy to the PHP built-in server running inside the container
    # For production on Railway, it's better to use a proper WSGI server or Nginx,
    # but for a simple tool, we can spawn a PHP process or handle it simply.
    
    # NOTE: Serving PHP dynamically via Flask is slow and complex.
    # The recommended way on Railway is to spin up separate containers per project (advanced).
    # However, for this tool, we will assume the user runs the PHP server manually or we just link the path.
    
    # SIMPLIFIED APPROACH:
    # We will just return a link to the port if we were running multiple ports.
    # Since Railway only gives ONE port (443), we cannot run 10 PHP servers easily on 1 container.
    
    return f"<h3>Project {project_name} Files are Ready.</h3><p>This path is for demonstration. To serve dynamic PHP sites on Railway, you would typically need a wildcard domain setup or a dedicated container per site.</p>"

if __name__ == "__main__":
    # Railway provides the PORT environment variable
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)