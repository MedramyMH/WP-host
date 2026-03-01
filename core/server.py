import subprocess
import webbrowser
import os
import platform
from core.utils import print_success, print_info

class ServerManager:
    def __init__(self, wp_path, php_exec, port=8000):
        self.wp_path = wp_path
        self.php_exec = php_exec
        self.port = port
        self.process = None

    def start(self):
        url = f"http://localhost:{self.port}"
        print_info(f"Starting server at {url}")
        print_info("Press CTRL+C to stop the server.")
        
        # Command: php -S localhost:8000 -t "path/to/wordpress"
        cmd = [self.php_exec, "-S", f"localhost:{self.port}", "-t", self.wp_path]
        
        # Open browser after 2 seconds
        # (In a real app, we'd check if the server is up first)
        import threading
        def open_browser():
            import time
            time.sleep(2)
            webbrowser.open(url)
        
        threading.Thread(target=open_browser).start()
        print_success("Server is running! Open your browser.")

        try:
            # Run the server process
            subprocess.run(cmd)
        except KeyboardInterrupt:
            print_info("Server stopped.")