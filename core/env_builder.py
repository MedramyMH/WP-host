import os
import requests
import zipfile
import platform
import sys
import subprocess
from core.utils import print_info, print_success, print_error

PHP_DOWNLOAD_URL = "https://windows.php.net/downloads/releases/archives/php-8.2.0-nts-Win32-vs16-x64.zip"

class PortableEnvironment:
    def __init__(self, tools_path):
        self.tools_path = tools_path
        self.php_path = os.path.join(tools_path, 'php')
        self.php_exec = os.path.join(self.php_path, 'php.exe') if platform.system() == 'Windows' else 'php'

    def ensure_php_exists(self):
        # Check if PHP executable exists
        if os.path.exists(self.php_exec):
            # Always ensure configuration is correct on startup
            self._configure_php_ini()
            print_success("Portable PHP found and configured.")
            return True

        print_info("Setting up Portable PHP environment (one-time setup)...")
        os.makedirs(self.tools_path, exist_ok=True)
        
        zip_path = os.path.join(self.tools_path, 'php.zip')
        
        try:
            print_info("Downloading PHP binary...")
            r = requests.get(PHP_DOWNLOAD_URL, stream=True)
            with open(zip_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=1024):
                    f.write(chunk)

            print_info("Extracting PHP...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.php_path)
            
            os.remove(zip_path)
            
            self._configure_php_ini()
            print_success("Portable PHP installed.")
            return True
        except Exception as e:
            print_error(f"Failed to setup PHP: {e}")
            return False

    def _configure_php_ini(self):
        ini_dev = os.path.join(self.php_path, 'php.ini-development')
        ini_prod = os.path.join(self.php_path, 'php.ini')
        
        source_file = ini_dev
        # If we already have a php.ini, use it as source to preserve previous manual edits if any, 
        # but for this tool, we usually prefer a clean slate from development template.
        # To fix your specific issue, we strictly use the template or existing file.
        if not os.path.exists(ini_dev):
            if os.path.exists(ini_prod):
                source_file = ini_prod
            else:
                return

        try:
            with open(source_file, 'r') as f:
                content = f.read()
            
            # ---------------------------------------------------------
            # 1. CRITICAL: Set extension directory
            # ---------------------------------------------------------
            ext_dir = os.path.join(self.php_path, 'ext')
            # Handle different formatting styles in php.ini
            content = content.replace(';extension_dir = "ext"', f'extension_dir = "{ext_dir}"')
            content = content.replace(';extension_dir="ext"', f'extension_dir="{ext_dir}"')

            # ---------------------------------------------------------
            # 2. Enable Extensions
            # ---------------------------------------------------------
            content = content.replace(';extension=pdo_sqlite', 'extension=pdo_sqlite')
            content = content.replace(';extension=sqlite3', 'extension=sqlite3')
            content = content.replace(';extension=curl', 'extension=curl')
            content = content.replace(';extension=mbstring', 'extension=mbstring')
            content = content.replace(';extension=openssl', 'extension=openssl')
            
            # ---------------------------------------------------------
            # 3. FIX: Increase Timeouts & Limits
            # ---------------------------------------------------------
            content = content.replace('max_execution_time = 30', 'max_execution_time = 300')
            content = content.replace('max_input_time = 60', 'max_input_time = 300')
            
            # Socket timeout
            content = content.replace(';default_socket_timeout = 60', 'default_socket_timeout = 300')
            content = content.replace('default_socket_timeout = 60', 'default_socket_timeout = 300')
            
            # ---------------------------------------------------------
            # 4. FIX: Increase Upload Limits (Set to 64MB)
            # ---------------------------------------------------------
            content = content.replace('post_max_size = 8M', 'post_max_size = 64M')
            content = content.replace('upload_max_filesize = 2M', 'upload_max_filesize = 64M')
            
            # Fallback: force append if specific defaults weren't found
            if 'post_max_size' not in content: content += "\npost_max_size = 64M\n"
            if 'upload_max_filesize' not in content: content += "\nupload_max_filesize = 64M\n"

            # ---------------------------------------------------------
            # 5. Enable Errors for debugging
            # ---------------------------------------------------------
            content = content.replace('display_errors = Off', 'display_errors = On')
            
            # Write the final configuration
            with open(ini_prod, 'w') as f:
                f.write(content)
            
            # Verification
            self._verify_sqlite()

        except Exception as e:
            print_error(f"Error configuring PHP: {e}")

    def _verify_sqlite(self):
        try:
            res = subprocess.run([self.php_exec, "-m"], capture_output=True, text=True)
            if "pdo_sqlite" not in res.stdout:
                print_error("Failed to enable SQLite extension. Check PHP setup.")
            else:
                # Only print success if we just configured it
                pass 
        except Exception as e:
            print_error(f"PHP verification failed: {e}")