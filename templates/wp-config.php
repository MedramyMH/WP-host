<?php
/**
 * Custom WordPress Configuration for Portable SQLite
 */

// --- SQLite Configuration ---
define('DB_DIR', __DIR__ . '/wp-content/database');
define('DB_FILE', 'wordpress.sqlite');

// --- Security Keys ---
define('AUTH_KEY',         'put your unique phrase here');
define('SECURE_AUTH_KEY',  'put your unique phrase here');
define('LOGGED_IN_KEY',    'put your unique phrase here');
define('NONCE_KEY',        'put your unique phrase here');
define('AUTH_SALT',        'put your unique phrase here');
define('SECURE_AUTH_SALT', 'put your unique phrase here');
define('LOGGED_IN_SALT',   'put your unique phrase here');
define('NONCE_SALT',       'put your unique phrase here');

// --- FIX: Offline / Localhost Settings ---
// This prevents WordPress from trying to call wordpress.org which causes timeouts
define('WP_HTTP_BLOCK_EXTERNAL', true);
// Allow local requests if needed (optional)
define('WP_ACCESSIBLE_HOSTS', 'localhost, 127.0.0.1');

// Force filesystem method to 'direct' so it doesn't ask for FTP credentials
define('FS_METHOD', 'direct');

// --- Development Settings ---
define('WP_DEBUG', true);
define('WP_DEBUG_LOG', true);
define('WP_DEBUG_DISPLAY', false);

 $table_prefix = 'wp_';

/* That's all, stop editing! Happy publishing. */

/** Absolute path to the WordPress directory. */
if ( ! defined( 'ABSPATH' ) ) {
    define( 'ABSPATH', __DIR__ . '/' );
}

require_once ABSPATH . 'wp-settings.php';