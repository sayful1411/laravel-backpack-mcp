"""
PHP Parser - Parse and modify Laravel Backpack CRUD controllers.

This module provides functionality to parse PHP CRUD controller files,
extract configuration (model, route, fields, columns), and safely modify them.
"""

import re
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class PHPParser:
    """Parse and modify PHP CRUD controller files."""

    # Regex patterns for PHP parsing
    PATTERNS = {
        "class_declaration": r"class\s+(\w+)\s+extends\s+\w*Controller",
        "set_model": r"\$this->crud->setModel\s*\(\s*([\\A-Za-z0-9_]+)::class\s*\)",
        "set_route": r"\$this->crud->setRoute\s*\(\s*['\"]([^'\"]+)['\"]\s*\)",
        "set_entity_name": r"\$this->crud->setEntityName\s*\(\s*['\"]([^'\"]+)['\"]\s*(?:,\s*['\"]([^'\"]+)['\"]\s*)?\)",
        "method_start": r"(public\s+function\s+(\w+)\s*\([^)]*\)\s*\{)",
        "method_end": r"^\s*\}",
        "field_call": r"\$this->crud->addField\s*\((.*?)\);",
        "column_call": r"\$this->crud->addColumn\s*\((.*?)\);",
        "filter_call": r"\$this->crud->addFilter\s*\((.*?)\);",
    }

    def __init__(self, file_path: str):
        """
        Initialize PHP parser for a specific file.

        Args:
            file_path: Path to PHP controller file
        """
        self.file_path = file_path
        self.content = None
        self.lines = []
        self.config = {}

        # Load file content
        self._load_file()

    def _load_file(self) -> bool:
        """Load file content."""
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                self.content = f.read()
                self.lines = self.content.split("\n")
            logger.debug(f"Loaded file: {self.file_path}")
            return True
        except Exception as e:
            logger.error(f"Error loading file {self.file_path}: {e}")
            return False

    def extract_crud_config(self) -> Dict[str, Any]:
        """
        Extract complete CRUD configuration from controller.

        Returns:
            Dictionary containing:
                - class_name: Controller class name
                - model: Model class name
                - route: Route prefix
                - fields: List of fields from create/update operations
                - columns: List of columns from list operation
                - filters: List of filters from list operation
        """
        if not self.content:
            return {}

        config = {
            "class_name": self._extract_class_name(),
            "model": self._extract_model(),
            "route": self._extract_route(),
            "entity_name": self._extract_entity_name(),
            "fields": self._extract_fields(),
            "columns": self._extract_columns(),
            "filters": self._extract_filters(),
        }

        self.config = config
        return config

    def _extract_class_name(self) -> Optional[str]:
        """Extract class name from controller."""
        match = re.search(self.PATTERNS["class_declaration"], self.content)
        return match.group(1) if match else None

    def _extract_model(self) -> Optional[str]:
        """Extract model name from setModel() call."""
        match = re.search(self.PATTERNS["set_model"], self.content)
        if match:
            model = match.group(1)
            # Extract just the class name if namespaced
            if "\\" in model:
                model = model.split("\\")[-1]
            return model
        return None

    def _extract_route(self) -> Optional[str]:
        """Extract route from setRoute() call."""
        match = re.search(self.PATTERNS["set_route"], self.content)
        return match.group(1) if match else None

    def _extract_entity_name(self) -> Optional[str]:
        """Extract entity name from setEntityName() call."""
        match = re.search(self.PATTERNS["set_entity_name"], self.content)
        if match:
            return {
                "singular": match.group(1),
                "plural": match.group(2) if match.group(2) else None,
            }
        return None

    def _extract_fields(self) -> List[Dict[str, Any]]:
        """Extract fields from setupCreateOperation() method."""
        method_content = self._extract_method_content("setupCreateOperation")
        if not method_content:
            return []

        fields = []
        for match in re.finditer(self.PATTERNS["field_call"], method_content, re.DOTALL):
            field_str = match.group(1)
            field = self._parse_field_array(field_str)
            if field:
                fields.append(field)

        return fields

    def _extract_columns(self) -> List[Dict[str, Any]]:
        """Extract columns from setupListOperation() method."""
        method_content = self._extract_method_content("setupListOperation")
        if not method_content:
            return []

        columns = []
        for match in re.finditer(self.PATTERNS["column_call"], method_content, re.DOTALL):
            column_str = match.group(1)
            column = self._parse_field_array(column_str)
            if column:
                columns.append(column)

        return columns

    def _extract_filters(self) -> List[Dict[str, Any]]:
        """Extract filters from setupListOperation() method."""
        method_content = self._extract_method_content("setupListOperation")
        if not method_content:
            return []

        filters = []
        for match in re.finditer(self.PATTERNS["filter_call"], method_content, re.DOTALL):
            filter_str = match.group(1)
            filter_config = self._parse_field_array(filter_str)
            if filter_config:
                filters.append(filter_config)

        return filters

    def _extract_method_content(self, method_name: str) -> Optional[str]:
        """
        Extract content of a specific method.

        Args:
            method_name: Name of the method to extract

        Returns:
            Method content as string, or None if not found
        """
        # Find method start (match both public and protected)
        pattern = rf"(public|protected|private)\s+function\s+{method_name}\s*\([^)]*\)\s*\{{"
        match = re.search(pattern, self.content)

        if not match:
            return None

        # Extract content starting from method start
        start_pos = match.end()
        depth = 1
        end_pos = start_pos

        # Track braces to find method end
        for i in range(start_pos, len(self.content)):
            if self.content[i] == "{":
                depth += 1
            elif self.content[i] == "}":
                depth -= 1
                if depth == 0:
                    end_pos = i
                    break

        return self.content[start_pos:end_pos]

    def _parse_field_array(self, array_str: str) -> Optional[Dict[str, Any]]:
        """
        Parse PHP array syntax to Python dictionary.

        Args:
            array_str: PHP array string (e.g., "['name' => 'value', 'type' => 'text']")

        Returns:
            Parsed dictionary, or None if parsing fails
        """
        try:
            # Clean up the string
            array_str = array_str.strip()

            # Handle both array() and [] syntax
            if array_str.startswith("array("):
                array_str = "[" + array_str[6:]
            elif array_str.startswith("["):
                array_str = array_str[1:]
            else:
                # Not an array, might be a chained call
                # Try to parse as method chain
                return self._parse_chained_call(array_str)

            # Find matching bracket
            depth = 1
            end_pos = 0
            for i in range(1, len(array_str)):
                if array_str[i] == "[":
                    depth += 1
                elif array_str[i] == "]":
                    depth -= 1
                    if depth == 0:
                        end_pos = i
                        break

            array_str = array_str[:end_pos]

            # Parse key-value pairs
            result = {}
            # Split by commas that are not inside nested arrays or strings
            parts = self._split_array_elements(array_str)

            for part in parts:
                if "=>" in part:
                    key, value = part.split("=>", 1)
                    key = key.strip().strip("'\"")
                    value = value.strip()
                    # Remove quotes from strings
                    if value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    elif value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    result[key] = value

            return result if result else None
        except Exception as e:
            logger.debug(f"Error parsing field array: {e}")
            return None

    def _parse_chained_call(self, call_str: str) -> Optional[Dict[str, Any]]:
        """
        Parse chained method calls like ->text()->name('field_name').

        Args:
            call_str: Chained method call string

        Returns:
            Parsed dictionary with type and name
        """
        try:
            result = {}

            # Extract type from method name
            type_match = re.search(r"->(\w+)\s*\(", call_str)
            if type_match:
                result["type"] = type_match.group(1)

            # Extract name from ->name() call
            name_match = re.search(r"->name\s*\(\s*['\"]([^'\"]+)['\"]\s*\)", call_str)
            if name_match:
                result["name"] = name_match.group(1)

            # Extract label from ->label() call
            label_match = re.search(r"->label\s*\(\s*['\"]([^'\"]+)['\"]\s*\)", call_str)
            if label_match:
                result["label"] = label_match.group(1)

            return result if result else None
        except Exception as e:
            logger.debug(f"Error parsing chained call: {e}")
            return None

    def _split_array_elements(self, array_str: str) -> List[str]:
        """
        Split array string into elements, respecting nested arrays.

        Args:
            array_str: Array content string

        Returns:
            List of array elements
        """
        elements = []
        current = ""
        depth = 0
        in_string = False
        string_char = None

        for char in array_str:
            if not in_string:
                if char in ["'", '"']:
                    in_string = True
                    string_char = char
                    current += char
                elif char == "[":
                    depth += 1
                    current += char
                elif char == "]":
                    depth -= 1
                    current += char
                elif char == "," and depth == 0:
                    elements.append(current.strip())
                    current = ""
                else:
                    current += char
            else:
                current += char
                if char == string_char and (len(current) < 2 or current[-2] != "\\"):
                    in_string = False

        if current.strip():
            elements.append(current.strip())

        return elements

    def add_field_to_method(self, method_name: str, field: Dict[str, Any]) -> bool:
        """
        Add a field to a specific method (setupCreateOperation or setupUpdateOperation).

        Args:
            method_name: Name of the method to modify
            field: Field configuration dictionary

        Returns:
            True if field was added successfully, False otherwise
        """
        try:
            # Generate PHP field code
            field_code = self._generate_field_code(field)

            # Find method
            method_pattern = rf"(public\s+function\s+{method_name}\s*\([^)]*\)\s*\{{)"
            match = re.search(method_pattern, self.content)

            if not match:
                logger.warning(f"Method {method_name} not found")
                return False

            # Find position to insert field (before closing brace)
            method_content = self._extract_method_content(method_name)
            if not method_content:
                return False

            # Find method end position
            method_start = match.end()
            depth = 1
            insert_pos = 0

            for i in range(method_start, len(self.content)):
                if self.content[i] == "{":
                    depth += 1
                elif self.content[i] == "}":
                    depth -= 1
                    if depth == 0:
                        # Insert before closing brace
                        insert_pos = i
                        break

            # Insert field code
            indent = "        "  # 8 spaces for method content indentation
            new_content = (
                self.content[:insert_pos]
                + f"\n{indent}{field_code};"
                + self.content[insert_pos:]
            )

            self.content = new_content
            return True
        except Exception as e:
            logger.error(f"Error adding field to {method_name}: {e}")
            return False

    def add_column_to_method(self, column: Dict[str, Any]) -> bool:
        """
        Add a column to setupListOperation method.

        Args:
            column: Column configuration dictionary

        Returns:
            True if column was added successfully, False otherwise
        """
        return self.add_field_to_method("setupListOperation", column)

    def _generate_field_code(self, field: Dict[str, Any]) -> str:
        """
        Generate PHP field code from field configuration.

        Args:
            field: Field configuration dictionary

        Returns:
            PHP code string
        """
        field_type = field.get("type", "text")
        field_name = field.get("name", "")

        # Start with type method
        code = f"$this->crud->addField([{self._generate_array_code(field)}])"

        return code

    def _generate_array_code(self, config: Dict[str, Any]) -> str:
        """
        Generate PHP array code from dictionary.

        Args:
            config: Configuration dictionary

        Returns:
            PHP array syntax string
        """
        pairs = []
        for key, value in config.items():
            if isinstance(value, str):
                pairs.append(f"'{key}' => '{value}'")
            elif isinstance(value, bool):
                pairs.append(f"'{key}' => {'true' if value else 'false'}")
            elif isinstance(value, (int, float)):
                pairs.append(f"'{key}' => {value}")
            elif isinstance(value, list):
                # Handle arrays
                array_items = ", ".join([f"'{v}'" for v in value])
                pairs.append(f"'{key}' => [{array_items}]")
            else:
                pairs.append(f"'{key}' => '{value}'")

        return ", ".join(pairs)

    def save(self) -> bool:
        """
        Save modified content back to file.

        Returns:
            True if saved successfully, False otherwise
        """
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                f.write(self.content)
            logger.info(f"Saved file: {self.file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving file {self.file_path}: {e}")
            return False

    def get_content(self) -> Optional[str]:
        """
        Get current content of the file.

        Returns:
            File content as string, or None if not loaded
        """
        return self.content
