import os
import shutil
import io
import zipfile
from flask import Flask, request, render_template_string, redirect, url_for, send_file
from core.sqlite_setup import SQLiteManager
from core.utils import print_info, print_success

app = Flask(__name__)

# Define paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_WP = os.path.join(BASE_DIR, 'original_wordpress')
PROJECTS_DIR = os.path.join(BASE_DIR, 'projects')

# Ensure projects directory exists
os.makedirs(PROJECTS_DIR, exist_ok=True)

# HTML Template with Download Button
HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>WP Cloud Builder</title>
    <style>
        body { font-family: sans-serif; max-width: 800px; margin: 50px auto; line-height: 1.6; }
        input[type="text"] { padding: 10px; width: 300px; border: 1px solid #ccc; }
        input[type="submit"] { padding: 10px 20px; background: #0073aa; color: white; border: none; cursor: pointer; }
        .success { color: green; padding: 10px; background: #e7f7e7; border-left: 5px solid green; }
        .error { color: red; padding: 10px; background: #f7e7e7; border-left: 5px solid red; }
        .project-list { margin-top: 30px; }
        .project-item { 
            padding: 15px; 
            background: #fff; 
            margin-bottom: 10px; 
            border: 1px solid #ddd; 
            border-radius: 5px; 
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .project-name { font-weight: bold; font-size: 1.1em; }
        .btn { text-decoration: none; padding: 8px 15px; background: #0073aa; color: white; border-radius: 3px; }
        .btn:hover { background: #005177; }
    </style>
</head>
<body>
    <h1>☁️ WordPress Cloud Builder</h1>
    <p>Create a portable WordPress project. Download it and run locally.</p>
    
    {% if message %}
        <div class="{{ message_type }}">{{ message }}</div>
    {% endif %}

    <form method="POST">
        <input type="text" name="project_name" placeholder="Enter Project Name (e.g., my-shop)" required>
        <input type="submit" value="Create Project">
    </form>

    <div class="project-list">
        <h3>Generated Projects:</h3>
        {% if not projects %}
            <p>No projects created yet.</p>
        {% endif %}
        {% for project in projects %}
        <div class="project-item">
            <span class="project-name">{{ project.name }}</span>
            <div>
                <a href="/download/{{ project.name }}" class="btn">⬇️ Download Zip</a>
            </div>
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
                    # 1. Copy Original WordPress
                    print_info(f"Creating project {project_name}...")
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
                    
                    message = f"Project '{project_name}' created! Click Download to get it."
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

@app.route("/download/<project_name>")
def download_project(project_name):
    project_path = os.path.join(PROJECTS_DIR, project_name)
    
    if not os.path.exists(project_path):
        return "Project not found", 404

    # Create ZIP in memory
    memory_file = io.BytesIO()
    
    # We need to ignore the 'database' temporary files if they are large, 
    # but for a new project, it's fine.
    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(project_path):
            for file in files:
                file_path = os.path.join(root, file)
                # Calculate archive name (relative path inside zip)
                arcname = os.path.relpath(file_path, project_path)
                zf.write(file_path, arcname)
    
    memory_file.seek(0)
    
    return send_file(
        memory_file, 
        download_name=f"{project_name}.zip", 
        as_attachment=True,
        mimetype='application/zip'
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
