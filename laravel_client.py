"""
Laravel Client - Detects and interfaces with Laravel Backpack projects.

This module provides functionality to detect Laravel projects with Backpack installed,
validate project structure, and provide paths to key project directories.
"""

import os
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LaravelClient:
    """Client for interacting with Laravel Backpack projects."""

    # Laravel project markers
    ARTISAN_FILE = "artisan"
    COMPOSER_FILE = "composer.json"
    BACKPACK_VENDOR = "vendor/backpack"
    LARAVEL_FRAMEWORK = "laravel/framework"

    # Laravel directory structure
    APP_DIR = "app"
    MODELS_DIR = "app/Models"
    CONTROLLERS_DIR = "app/Http/Controllers"
    ADMIN_CONTROLLERS_DIR = "app/Http/Controllers/Admin"
    REQUESTS_DIR = "app/Http/Requests"
    MIGRATIONS_DIR = "database/migrations"
    ROUTES_FILE = "routes/backpack.php"

    def __init__(self, project_path: Optional[str] = None):
        """
        Initialize the Laravel client.

        Args:
            project_path: Optional path to Laravel project. If not provided,
                         will attempt to auto-detect from environment or current directory.
        """
        load_dotenv()

        self.project_path = project_path or os.getenv("LARAVEL_PROJECT_PATH")
        self.php_binary = os.getenv("PHP_BINARY", "php")
        self.debug = os.getenv("DEBUG", "false").lower() == "true"
        self.backup_dir = os.getenv("BACKUP_DIR", ".mcp_backups")

        if self.debug:
            logging.getLogger().setLevel(logging.DEBUG)

        # Auto-detect project path if not provided
        if not self.project_path:
            self.project_path = self._detect_project_path()

        if self.project_path:
            self.project_path = os.path.abspath(self.project_path)

        logger.debug(f"LaravelClient initialized with project_path: {self.project_path}")

    def _detect_project_path(self) -> Optional[str]:
        """
        Auto-detect Laravel project path by scanning upward from current directory.

        Returns:
            Absolute path to Laravel project root, or None if not found.
        """
        current_dir = os.getcwd()

        # Search upward from current directory
        while current_dir != "/":
            logger.debug(f"Checking directory: {current_dir}")

            # Check for artisan file
            artisan_path = os.path.join(current_dir, self.ARTISAN_FILE)
            if os.path.isfile(artisan_path):
                # Verify it's a Laravel project
                composer_path = os.path.join(current_dir, self.COMPOSER_FILE)
                if os.path.isfile(composer_path):
                    # Check for Laravel framework in composer.json
                    if self._validate_composer(composer_path):
                        # Check for Backpack
                        backpack_path = os.path.join(current_dir, self.BACKPACK_VENDOR)
                        if os.path.isdir(backpack_path):
                            logger.info(f"Found Laravel Backpack project at: {current_dir}")
                            return current_dir
                        else:
                            logger.warning(f"Found Laravel project but Backpack not installed: {current_dir}")

            # Move up one directory
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        logger.error("Could not find Laravel Backpack project")
        return None

    def _validate_composer(self, composer_path: str) -> bool:
        """
        Validate that composer.json contains Laravel framework.

        Args:
            composer_path: Path to composer.json file

        Returns:
            True if Laravel framework is found, False otherwise.
        """
        try:
            with open(composer_path, "r") as f:
                composer_data = json.load(f)

            # Check require section
            require = composer_data.get("require", {})
            if self.LARAVEL_FRAMEWORK in require:
                return True

            # Check require-dev section
            require_dev = composer_data.get("require-dev", {})
            if self.LARAVEL_FRAMEWORK in require_dev:
                return True

            return False
        except Exception as e:
            logger.debug(f"Error reading composer.json: {e}")
            return False

    def validate(self) -> bool:
        """
        Validate that the current path is a valid Laravel Backpack project.

        Returns:
            True if valid Laravel Backpack project, False otherwise.
        """
        if not self.project_path:
            logger.error("No project path set")
            return False

        # Check artisan file exists and is executable
        artisan_path = os.path.join(self.project_path, self.ARTISAN_FILE)
        if not os.path.isfile(artisan_path):
            logger.error(f"Artisan file not found: {artisan_path}")
            return False

        # Check composer.json exists
        composer_path = os.path.join(self.project_path, self.COMPOSER_FILE)
        if not os.path.isfile(composer_path):
            logger.error(f"Composer file not found: {composer_path}")
            return False

        # Check for Backpack
        backpack_path = os.path.join(self.project_path, self.BACKPACK_VENDOR)
        if not os.path.isdir(backpack_path):
            logger.error(f"Backpack not found: {backpack_path}")
            return False

        # Check app directory structure
        app_path = os.path.join(self.project_path, self.APP_DIR)
        if not os.path.isdir(app_path):
            logger.error(f"App directory not found: {app_path}")
            return False

        logger.info("Laravel Backpack project validated successfully")
        return True

    def get_path(self, *subdirs: str) -> str:
        """
        Get absolute path within Laravel project.

        Args:
            *subdirs: Subdirectories to join with project path

        Returns:
            Absolute path to specified location
        """
        if not self.project_path:
            raise RuntimeError("Project path not set")
        return os.path.join(self.project_path, *subdirs)

    def get_models_path(self, model_name: str) -> str:
        """
        Get path to model file.

        Args:
            model_name: Name of the model class

        Returns:
            Absolute path to model file
        """
        return self.get_path(self.MODELS_DIR, f"{model_name}.php")

    def get_controller_path(self, model_name: str) -> str:
        """
        Get path to CRUD controller file.

        Args:
            model_name: Name of the model (controller will be {ModelName}CrudController)

        Returns:
            Absolute path to controller file
        """
        controller_name = f"{model_name}CrudController"
        return self.get_path(self.ADMIN_CONTROLLERS_DIR, f"{controller_name}.php")

    def get_request_path(self, model_name: str) -> str:
        """
        Get path to request validation file.

        Args:
            model_name: Name of the model

        Returns:
            Absolute path to request file
        """
        return self.get_path(self.REQUESTS_DIR, f"{model_name}Request.php")

    def get_migration_path(self, migration_name: str) -> str:
        """
        Get path to migration file (by searching for partial name match).

        Args:
            migration_name: Partial name of the migration (e.g., "create_products_table")

        Returns:
            Absolute path to migration file, or None if not found
        """
        migrations_dir = self.get_path(self.MIGRATIONS_DIR)

        if not os.path.isdir(migrations_dir):
            return None

        try:
            for filename in os.listdir(migrations_dir):
                if migration_name in filename and filename.endswith(".php"):
                    return os.path.join(migrations_dir, filename)
        except Exception as e:
            logger.debug(f"Error scanning migrations: {e}")

        return None

    def list_controllers(self) -> list[str]:
        """
        List all CRUD controllers in the Admin directory.

        Returns:
            List of controller filenames (without .php extension)
        """
        controllers_dir = self.get_path(self.ADMIN_CONTROLLERS_DIR)

        if not os.path.isdir(controllers_dir):
            logger.warning(f"Admin controllers directory not found: {controllers_dir}")
            return []

        try:
            controllers = []
            for filename in os.listdir(controllers_dir):
                if filename.endswith("CrudController.php"):
                    # Remove .php extension
                    controllers.append(filename[:-4])
            return sorted(controllers)
        except Exception as e:
            logger.error(f"Error listing controllers: {e}")
            return []

    def ensure_directory(self, directory: str) -> bool:
        """
        Ensure a directory exists, creating it if necessary.

        Args:
            directory: Directory path (relative to project root)

        Returns:
            True if directory exists or was created, False on error
        """
        full_path = self.get_path(directory)

        try:
            os.makedirs(full_path, exist_ok=True)
            return True
        except Exception as e:
            logger.error(f"Error creating directory {full_path}: {e}")
            return False

    def create_backup(self, file_path: str) -> Optional[str]:
        """
        Create a backup of a file before modification.

        Args:
            file_path: Path to file to backup

        Returns:
            Path to backup file, or None on failure
        """
        try:
            import shutil
            from datetime import datetime

            # Ensure backup directory exists
            backup_base = self.get_path(self.backup_dir)
            os.makedirs(backup_base, exist_ok=True)

            # Create backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            rel_path = os.path.relpath(file_path, self.project_path)
            backup_filename = f"{timestamp}_{rel_path.replace('/', '_')}"
            backup_path = os.path.join(backup_base, backup_filename)

            # Copy file
            shutil.copy2(file_path, backup_path)
            logger.info(f"Created backup: {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
            return None

    def get_project_info(self) -> Dict[str, Any]:
        """
        Get information about the Laravel project.

        Returns:
            Dictionary with project information
        """
        info = {
            "project_path": self.project_path,
            "valid": False,
            "has_backpack": False,
            "laravel_version": None,
        }

        if not self.project_path:
            return info

        # Validate project
        info["valid"] = self.validate()

        if info["valid"]:
            info["has_backpack"] = True

            # Try to get Laravel version from composer.lock
            composer_lock = self.get_path("composer.lock")
            if os.path.isfile(composer_lock):
                try:
                    with open(composer_lock, "r") as f:
                        lock_data = json.load(f)

                    for package in lock_data.get("packages", []):
                        if package.get("name") == "laravel/framework":
                            info["laravel_version"] = package.get("version", "unknown")
                            break
                except Exception as e:
                    logger.debug(f"Error reading composer.lock: {e}")

        return info

    def get_absolute_path(self) -> str:
        """
        Get the absolute project path.

        Returns:
            Absolute path to Laravel project root
        """
        if not self.project_path:
            raise RuntimeError("Project path not set")
        return self.project_path
