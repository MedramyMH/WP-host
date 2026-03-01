import os
import sys
import click
import shutil
import platform

# Add core to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.utils import print_info, print_success, print_error
from core.env_builder import PortableEnvironment
from core.sqlite_setup import SQLiteManager
from core.server import ServerManager

# Global Tools Path (where PHP is stored)
TOOLS_DIR = os.path.join(os.path.dirname(__file__), '.tools')

@click.group()
def cli():
    """Portable WordPress Local Machine (Zero Dependencies)"""
    pass

@cli.command()
@click.option('--path', prompt='Path to WordPress folder', help='Absolute path to the WordPress installation')
@click.option('--port', default=8000, help='Port to run the server on')
def start(path, port):
    """
    Detects WordPress, sets up SQLite DB, and starts a server.
    """
    
    # 1. Validate Path
    abs_path = os.path.abspath(path)
    if not os.path.exists(os.path.join(abs_path, 'wp-settings.php')):
        print_error("Invalid WordPress directory. 'wp-settings.php' not found.")
        return

    # 2. Setup Environment (Portable PHP)
    # If on Windows, we manage portable PHP. On Mac/Linux, we assume PHP is in PATH for this version.
    # To make it truly cross-platform without assumptions, you would need logic for Mac/Linux binaries too.
    
    env = PortableEnvironment(TOOLS_DIR)
    
    if platform.system() == "Windows":
        if not env.ensure_php_exists():
            return
        php_exec = env.php_exec
    else:
        # Mac/Linux users usually have php in path. 
        # For full standalone, you would implement 'ensure_php_exists' for these OSs too.
        php_exec = "php" 

    # 3. Configure SQLite
    sqlite_mgr = SQLiteManager(abs_path)
    db_location = sqlite_mgr.setup()

    # 4. Ensure wp-config.php exists
    config_src = os.path.join(os.path.dirname(__file__), 'templates', 'wp-config.php')
    config_dst = os.path.join(abs_path, 'wp-config.php')
    
    if not os.path.exists(config_dst):
        print_info("Creating wp-config.php...")
        shutil.copy(config_src, config_dst)
    else:
        print_info("wp-config.php already exists.")

    # 5. Start Server
    server = ServerManager(abs_path, php_exec, port)
    server.start()

if __name__ == '__main__':
    cli()