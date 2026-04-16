"""
Code Generator - Generate Laravel Backpack CRUD code from templates.

This module provides functionality to generate Laravel code files (models,
controllers, requests, migrations) from Jinja2 templates.
"""

import os
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, Template

logger = logging.getLogger(__name__)


class CodeGenerator:
    """Generate Laravel Backpack CRUD code from templates."""

    # Field type mappings (PHP to Laravel migration types)
    FIELD_TYPES = {
        "text": "string",
        "textarea": "text",
        "number": "integer",
        "email": "string",
        "password": "string",
        "select": "string",
        "select2": "string",
        "select_multiple": "text",
        "date": "date",
        "datetime": "datetime",
        "time": "time",
        "timestamp": "timestamp",
        "checkbox": "boolean",
        "radio": "string",
        "upload": "string",
        "image": "string",
        "relationship": "integer",
    }

    def __init__(self, template_dir: Optional[str] = None):
        """
        Initialize code generator.

        Args:
            template_dir: Path to templates directory (default: templates/ in module)
        """
        if template_dir is None:
            # Default to templates directory relative to this file
            template_dir = os.path.join(os.path.dirname(__file__), "templates")

        self.template_dir = template_dir
        self.env = Environment(loader=FileSystemLoader(template_dir))

        logger.debug(f"CodeGenerator initialized with templates from: {template_dir}")

    def generate_model(
        self,
        model_name: str,
        fields: Optional[List[Dict[str, Any]]] = None,
        table_name: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Generate a Laravel model.

        Args:
            model_name: Name of the model class
            fields: List of field definitions
            table_name: Custom table name (default: snake_case plural of model name)
            options: Additional options (uses_soft_deletes, uses_timestamps, etc.)

        Returns:
            Dictionary with:
                - success: bool
                - content: str (generated code)
                - filename: str
                - path: str (relative path)
        """
        try:
            # Prepare template context
            context = self._prepare_model_context(model_name, fields, table_name, options)

            # Load and render template
            template = self.env.get_template("model.tpl.php")
            content = template.render(**context)

            # Generate filename
            filename = f"{model_name}.php"
            path = f"app/Models/{filename}"

            logger.info(f"Generated model: {filename}")
            return {
                "success": True,
                "content": content,
                "filename": filename,
                "path": path,
                "context": context,
            }
        except Exception as e:
            logger.error(f"Error generating model: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def generate_controller(
        self,
        model_name: str,
        fields: Optional[List[Dict[str, Any]]] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Generate a Backpack CRUD controller.

        Args:
            model_name: Name of the model
            fields: List of field definitions
            options: Additional options (route, entity_name, etc.)

        Returns:
            Dictionary with:
                - success: bool
                - content: str (generated code)
                - filename: str
                - path: str (relative path)
        """
        try:
            # Prepare template context
            context = self._prepare_controller_context(model_name, fields, options)

            # Load and render template
            template = self.env.get_template("controller.tpl.php")
            content = template.render(**context)

            # Generate filename
            controller_name = f"{model_name}CrudController"
            filename = f"{controller_name}.php"
            path = f"app/Http/Controllers/Admin/{filename}"

            logger.info(f"Generated controller: {filename}")
            return {
                "success": True,
                "content": content,
                "filename": filename,
                "path": path,
                "context": context,
            }
        except Exception as e:
            logger.error(f"Error generating controller: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def generate_request(
        self,
        model_name: str,
        fields: Optional[List[Dict[str, Any]]] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Generate a Form Request validation class.

        Args:
            model_name: Name of the model
            fields: List of field definitions
            options: Additional options

        Returns:
            Dictionary with:
                - success: bool
                - content: str (generated code)
                - filename: str
                - path: str (relative path)
        """
        try:
            # Prepare template context
            context = self._prepare_request_context(model_name, fields, options)

            # Load and render template
            template = self.env.get_template("request.tpl.php")
            content = template.render(**context)

            # Generate filename
            request_name = f"{model_name}Request"
            filename = f"{request_name}.php"
            path = f"app/Http/Requests/{filename}"

            logger.info(f"Generated request: {filename}")
            return {
                "success": True,
                "content": content,
                "filename": filename,
                "path": path,
                "context": context,
            }
        except Exception as e:
            logger.error(f"Error generating request: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def generate_migration(
        self,
        table_name: str,
        fields: Optional[List[Dict[str, Any]]] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Generate a Laravel migration.

        Args:
            table_name: Name of the table
            fields: List of field definitions
            options: Additional options (uses_soft_deletes, etc.)

        Returns:
            Dictionary with:
                - success: bool
                - content: str (generated code)
                - filename: str
                - path: str (relative path)
        """
        try:
            # Prepare template context
            context = self._prepare_migration_context(table_name, fields, options)

            # Load and render template
            template = self.env.get_template("migration.tpl.php")
            content = template.render(**context)

            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y_%m_%d_%H%M%S")
            migration_name = f"create_{table_name}_table"
            filename = f"{timestamp}_{migration_name}.php"
            path = f"database/migrations/{filename}"

            logger.info(f"Generated migration: {filename}")
            return {
                "success": True,
                "content": content,
                "filename": filename,
                "path": path,
                "migration_name": migration_name,
                "context": context,
            }
        except Exception as e:
            logger.error(f"Error generating migration: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def _prepare_model_context(
        self,
        model_name: str,
        fields: Optional[List[Dict[str, Any]]],
        table_name: Optional[str],
        options: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Prepare template context for model generation."""
        # Ensure options is a dict
        if options is None:
            options = {}

        # Determine table name
        if table_name is None:
            table_name = self._to_table_name(model_name)

        # Separate fillable and cast fields
        fillable_fields = []
        cast_fields = []

        for field in fields or []:
            field_name = field.get("name")
            field_type = field.get("type", "text")

            # Add to fillable
            fillable_fields.append({"name": field_name})

            # Determine if field needs casting
            php_type = self._get_php_type(field_type)
            if php_type in ["datetime", "date", "array", "json", "boolean", "integer"]:
                cast_fields.append({"name": field_name, "cast_type": php_type})

        return {
            "model_name": model_name,
            "table_name": table_name,
            "fields": fields or [],
            "fillable_fields": fillable_fields,
            "cast_fields": cast_fields,
            "id_type": "int",  # Default
            "uses_soft_deletes": options.get("uses_soft_deletes", True),
            "uses_timestamps": options.get("uses_timestamps", True),
            "has_relationships": False,  # Can be extended later
            "relationships": [],
        }

    def _prepare_controller_context(
        self,
        model_name: str,
        fields: Optional[List[Dict[str, Any]]],
        options: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Prepare template context for controller generation."""
        # Ensure options is a dict
        if options is None:
            options = {}

        # Generate column definitions from fields
        columns = []
        for field in fields or []:
            columns.append({
                "name": field.get("name"),
                "label": field.get("label", self._to_label(field.get("name"))),
                "type": self._get_column_type(field.get("type", "text")),
            })

        return {
            "model_name": model_name,
            "controller_name": f"{model_name}CrudController",
            "request_name": f"{model_name}Request",
            "route_path": options.get("route", self._to_route(model_name)),
            "entity_name_singular": options.get(
                "entity_name_singular", self._to_entity_name(model_name)
            ),
            "entity_name_plural": options.get(
                "entity_name_plural", self._pluralize(self._to_entity_name(model_name))
            ),
            "fields": fields or [],
            "columns": columns,
        }

    def _prepare_request_context(
        self,
        model_name: str,
        fields: Optional[List[Dict[str, Any]]],
        options: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Prepare template context for request validation generation."""
        # Ensure options is a dict
        if options is None:
            options = {}

        # Generate validation rules from fields
        validation_rules = []
        for field in fields or []:
            rules = []
            field_type = field.get("type", "text")

            # Add required rule if field is required
            if field.get("required", False):
                rules.append("required")
            else:
                rules.append("nullable")

            # Add type-specific rules
            if field_type == "email":
                rules.append("email")
            elif field_type in ["number", "integer"]:
                rules.append("integer")
            elif field_type == "datetime":
                rules.append("date")
            elif field_type == "upload":
                rules.append("file")
                rules.append("max:10240")  # 10MB
            elif field_type == "image":
                rules.append("image")
                rules.append("max:10240")  # 10MB

            # Add string max length
            if field_type in ["text", "string", "email", "password"]:
                max_length = field.get("max_length", 255)
                rules.append(f"max:{max_length}")

            validation_rules.append({
                "name": field.get("name"),
                "label": field.get("label", self._to_label(field.get("name"))),
                "rules": rules,
            })

        return {
            "model_name": model_name,
            "request_name": f"{model_name}Request",
            "validation_rules": validation_rules,
            "custom_messages": [],  # Can be extended
        }

    def _prepare_migration_context(
        self,
        table_name: str,
        fields: Optional[List[Dict[str, Any]]],
        options: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Prepare template context for migration generation."""
        # Ensure options is a dict
        if options is None:
            options = {}

        # Convert field definitions to migration fields
        migration_fields = []
        for field in fields or []:
            field_type = field.get("type", "text")
            migration_type = self._get_migration_type(field_type)

            migration_field = {
                "name": field.get("name"),
                "type": migration_type,
            }

            # Add type-specific attributes
            if migration_type == "string" and "length" in field:
                migration_field["length"] = field["length"]

            if migration_type == "decimal":
                migration_field["total"] = field.get("total", 10)
                migration_field["places"] = field.get("places", 2)

            if migration_type in ["integer", "bigInteger"] and field.get("unsigned", False):
                migration_field["unsigned"] = True

            if field.get("nullable", False) and field.get("required") != True:
                migration_field["nullable"] = True

            if "default" in field:
                migration_field["default"] = field["default"]

            migration_fields.append(migration_field)

        return {
            "table_name": table_name,
            "migration_class_name": self._to_migration_class_name(table_name),
            "fields": migration_fields,
            "uses_soft_deletes": options.get("uses_soft_deletes", True),
        }

    def _to_table_name(self, model_name: str) -> str:
        """Convert model name to table name (snake_case plural)."""
        # Convert CamelCase to snake_case
        table = "".join([f"_{c.lower()}" if c.isupper() else c for c in model_name])
        table = table.lstrip("_")

        # Simple pluralization
        if not table.endswith("s"):
            table += "s"

        return table

    def _to_route(self, model_name: str) -> str:
        """Convert model name to route path (kebab-case)."""
        # Convert CamelCase to kebab-case
        route = "".join([f"-{c.lower()}" if c.isupper() else c for c in model_name])
        return route.lstrip("-")

    def _to_entity_name(self, model_name: str) -> str:
        """Convert model name to entity name (space-separated words)."""
        # Convert CamelCase to space-separated words
        return "".join([f" {c}" if c.isupper() else c for c in model_name]).strip()

    def _to_label(self, field_name: str) -> str:
        """Convert field name to label (Title Case)."""
        # Convert snake_case to Title Case
        return field_name.replace("_", " ").replace("-", " ").title()

    def _to_migration_class_name(self, table_name: str) -> str:
        """Convert table name to migration class name."""
        # Convert table_name to CreateTableNameTable
        words = table_name.replace("_", " ").replace("-", " ").split()
        return f"Create{''.join([w.title() for w in words])}Table"

    def _get_php_type(self, field_type: str) -> str:
        """Get PHP type from Backpack field type."""
        type_mapping = {
            "text": "string",
            "textarea": "string",
            "number": "integer",
            "email": "string",
            "password": "string",
            "date": "date",
            "datetime": "datetime",
            "timestamp": "timestamp",
            "checkbox": "boolean",
            "select": "string",
            "upload": "string",
            "image": "string",
        }
        return type_mapping.get(field_type, "string")

    def _get_column_type(self, field_type: str) -> str:
        """Get Backpack column type from field type."""
        type_mapping = {
            "text": "text",
            "textarea": "text",
            "number": "number",
            "email": "email",
            "password": "text",  # Don't show passwords in list
            "date": "date",
            "datetime": "datetime",
            "checkbox": "boolean",
            "select": "text",
            "upload": "text",
            "image": "image",
        }
        return type_mapping.get(field_type, "text")

    def _get_migration_type(self, field_type: str) -> str:
        """Get Laravel migration type from Backpack field type."""
        return self.FIELD_TYPES.get(field_type, "string")

    def _pluralize(self, word: str) -> str:
        """Simple pluralization."""
        if word.endswith("y"):
            return word[:-1] + "ies"
        elif not word.endswith("s"):
            return word + "s"
        return word
