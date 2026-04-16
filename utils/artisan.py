"""
Artisan Runner - Execute Laravel Artisan commands.

This module provides functionality to execute PHP artisan commands
and capture their output.
"""

import subprocess
import logging
from typing import Optional, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class ArtisanRunner:
    """Execute Laravel Artisan commands."""

    def __init__(self, project_path: str, php_binary: str = "php"):
        """
        Initialize Artisan runner.

        Args:
            project_path: Path to Laravel project
            php_binary: PHP binary path (default: "php")
        """
        self.project_path = project_path
        self.php_binary = php_binary

    def run(
        self,
        command: str,
        arguments: Optional[Dict[str, Any]] = None,
        options: Optional[Dict[str, Any]] = None,
        timeout: int = 60,
    ) -> Dict[str, Any]:
        """
        Run an artisan command.

        Args:
            command: Artisan command (e.g., "migrate", "backpack:crud")
            arguments: Command arguments (e.g., {"name": "Product"})
            options: Command options (e.g., {"force": True})
            timeout: Command timeout in seconds

        Returns:
            Dictionary with:
                - success: bool
                - exit_code: int
                - stdout: str
                - stderr: str
                - error: str (if failed)
        """
        try:
            # Build command
            cmd = [self.php_binary, "artisan", command]

            # Add arguments
            if arguments:
                for key, value in arguments.items():
                    if value is not None:
                        cmd.append(str(value))

            # Add options
            if options:
                for key, value in options.items():
                    if value is True:
                        cmd.append(f"--{key}")
                    elif value is not False and value is not None:
                        cmd.append(f"--{key}={value}")

            logger.debug(f"Running command: {' '.join(cmd)}")

            # Execute command
            result = subprocess.run(
                cmd,
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=timeout,
            )

            return {
                "success": result.returncode == 0,
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "command": " ".join(cmd),
            }
        except subprocess.TimeoutExpired:
            logger.error(f"Command timed out: {command}")
            return {
                "success": False,
                "error": f"Command timed out after {timeout} seconds",
                "exit_code": -1,
            }
        except Exception as e:
            logger.error(f"Error running command: {e}")
            return {
                "success": False,
                "error": str(e),
                "exit_code": -1,
            }

    def migrate(self, force: bool = False) -> Dict[str, Any]:
        """
        Run database migrations.

        Args:
            force: Force migration in production

        Returns:
            Command result dictionary
        """
        return self.run("migrate", options={"force": force})

    def migrate_rollback(self, steps: Optional[int] = None) -> Dict[str, Any]:
        """
        Rollback database migrations.

        Args:
            steps: Number of migrations to rollback

        Returns:
            Command result dictionary
        """
        arguments = {}
        if steps is not None:
            arguments["--step"] = steps

        return self.run("migrate:rollback", options=arguments)

    def migrate_refresh(self) -> Dict[str, Any]:
        """
        Refresh all migrations.

        Returns:
            Command result dictionary
        """
        return self.run("migrate:refresh")

    def migrate_fresh(self) -> Dict[str, Any]:
        """
        Drop all tables and re-run all migrations.

        Returns:
            Command result dictionary
        """
        return self.run("migrate:fresh")

    def backpack_build(self) -> Dict[str, Any]:
        """
        Build Backpack CRUD frontend assets.

        Returns:
            Command result dictionary
        """
        return self.run("backpack:build")

    def backpack_crud(self, name: str) -> Dict[str, Any]:
        """
        Generate a Backpack CRUD using the built-in command.

        Args:
            name: Name of the model/CRUD

        Returns:
            Command result dictionary
        """
        return self.run("backpack:crud", arguments={"name": name})

    def cache_clear(self) -> Dict[str, Any]:
        """
        Clear application cache.

        Returns:
            Command result dictionary
        """
        return self.run("cache:clear")

    def config_clear(self) -> Dict[str, Any]:
        """
        Clear configuration cache.

        Returns:
            Command result dictionary
        """
        return self.run("config:clear")

    def route_clear(self) -> Dict[str, Any]:
        """
        Clear route cache.

        Returns:
            Command result dictionary
        """
        return self.run("route:clear")

    def view_clear(self) -> Dict[str, Any]:
        """
        Clear compiled view cache.

        Returns:
            Command result dictionary
        """
        return self.run("view:clear")

    def optimize_clear(self) -> Dict[str, Any]:
        """
        Clear all cached optimizations.

        Returns:
            Command result dictionary
        """
        return self.run("optimize:clear")

    def db_seed(self, class_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Seed the database with records.

        Args:
            class_name: Specific seeder class to run

        Returns:
            Command result dictionary
        """
        options = {}
        if class_name:
            options["--class"] = class_name

        return self.run("db:seed", options=options)

    def storage_link(self) -> Dict[str, Any]:
        """
        Create the symbolic link for the storage directory.

        Returns:
            Command result dictionary
        """
        return self.run("storage:link")

    def key_generate(self) -> Dict[str, Any]:
        """
        Set the application key.

        Returns:
            Command result dictionary
        """
        return self.run("key:generate")
