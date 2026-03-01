import os
import socket
import logging
import platform
import sys
from colorama import Fore, Style

# Setup Logging
log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'development.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def print_success(msg):
    print(f"{Fore.GREEN}[SUCCESS] {msg}{Style.RESET_ALL}")

def print_error(msg):
    print(f"{Fore.RED}[ERROR] {msg}{Style.RESET_ALL}")

def print_info(msg):
    print(f"{Fore.CYAN}[INFO] {msg}{Style.RESET_ALL}")

def is_port_open(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        if s.connect_ex(('localhost', int(port))) == 0:
            return True
        return False
    finally:
        s.close()

def check_dependencies():
    """Check if Docker is installed and running."""
    if platform.system() == "Windows":
        docker_cmd = "docker"
    else:
        docker_cmd = "docker"
    
    try:
        import subprocess
        subprocess.run([docker_cmd, "--version"], check=True, capture_output=True)
        subprocess.run([docker_cmd, "info"], check=True, capture_output=True)
        return True
    except Exception:
        print_error("Docker is not running or installed. Please start Docker Desktop.")
        return False