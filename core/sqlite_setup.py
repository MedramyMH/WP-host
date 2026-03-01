import os
import shutil
import requests
import zipfile
from core.utils import print_info, print_success, print_error

# Official Plugin that contains the SQLite driver
SQLITE_PLUGIN_URL = "https://downloads.wordpress.org/plugin/sqlite-database-integration.zip"

class SQLiteManager:
    def __init__(self, wp_path):
        self.wp_path = wp_path
        self.wp_content = os.path.join(wp_path, 'wp-content')
        self.db_path = os.path.join(self.wp_content, 'database')

    def setup(self):
        print_info("Configuring SQLite Database...")
        
        # 1. Create database directory
        os.makedirs(self.db_path, exist_ok=True)
        
        # 2. Define paths
        plugin_dir = os.path.join(self.wp_content, 'plugins', 'sqlite-database-integration')
        source_db_file = os.path.join(plugin_dir, 'db.copy') # The plugin provides a copy file
        destination_db_file = os.path.join(self.wp_content, 'db.php')
        
        # 3. Download Plugin if not exists
        if not os.path.exists(plugin_dir):
            print_info("Downloading SQLite Integration Plugin...")
            zip_path = os.path.join(self.wp_content, 'sqlite.zip')
            
            try:
                r = requests.get(SQLITE_PLUGIN_URL)
                with open(zip_path, 'wb') as f:
                    f.write(r.content)
                
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(os.path.join(self.wp_content, 'plugins'))
                os.remove(zip_path)
                print_success("Plugin downloaded.")
            except Exception as e:
                print_error(f"Failed to download plugin: {e}")
                return None

        # 4. COPY db.php to wp-content
        # This is the CRITICAL step. Without this file, WordPress tries to use MySQL.
        
        # The plugin usually provides a 'db.copy' or 'db.php' inside its folder.
        # We check both possibilities.
        possible_sources = [
            os.path.join(plugin_dir, 'db.copy'),
            os.path.join(plugin_dir, 'db.php')
        ]

        found_source = None
        for src in possible_sources:
            if os.path.exists(src):
                found_source = src
                break
        
        if found_source:
            try:
                shutil.copy(found_source, destination_db_file)
                print_success("db.php drop-in installed successfully.")
            except Exception as e:
                print_error(f"Failed to copy db.php: {e}")
        else:
            print_error("Could not find db.copy or db.php inside the plugin folder.")
            print_info("You may need to manually get the db.php file from the SQLite Integration plugin.")
        
        return self.db_path