#!/usr/bin/env python3
"""
Laravel Backpack MCP Server - Main MCP server implementation.

This server provides tools for interacting with Laravel Backpack v7.x projects,
including CRUD generation, project inspection, and Artisan command execution.
"""

import asyncio
import json
import logging
import os
import sys
from typing import Any, Dict, List, Optional
from pathlib import Path

# Attempt to import mcp server library
try:
    from mcp.server.models import InitializationOptions
    from mcp.server import NotificationOptions, Server
    from mcp.server.stdio import stdio_server
    from pydantic import AnyUrl
    from mcp.types import (
        Resource,
        Tool,
        TextContent,
        ImageContent,
        EmbeddedResource,
    )
except ImportError:
    print("Error: mcp package not found. Please install: pip install 'mcp[cli]'", file=sys.stderr)
    sys.exit(1)

# Import local modules
from laravel_client import LaravelClient
from php_parser import PHPParser
from code_generator import CodeGenerator
from utils.artisan import ArtisanRunner

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create MCP server instance
server = Server("laravel-backpack-mcp")


def error_response(error_type: str, message: str) -> dict:
    """Generate a standardized error response."""
    return {
        "success": False,
        "error": {
            "type": error_type,
            "message": message
        }
    }


def success_response(data: Any) -> dict:
    """Generate a standardized success response."""
    return {
        "success": True,
        "data": data
    }


@server.list_resources()
async def handle_list_resources() -> list[Resource]:
    """List available resources."""
    return [
        Resource(
            uri="file://project-info",
            name="Laravel Project Information",
            description="Information about the detected Laravel Backpack project",
            mimeType="application/json",
        )
    ]


@server.read_resource()
async def handle_read_resource(uri: str) -> str:
    """Read a resource."""
    if uri == "file://project-info":
        try:
            client = LaravelClient()
            info = client.get_project_info()
            return json.dumps(info, indent=2)
        except Exception as e:
            logger.error(f"Error reading project info: {e}")
            return json.dumps({"error": str(e)}, indent=2)
    else:
        raise ValueError(f"Unknown resource: {uri}")


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """List available MCP tools."""
    return [
        Tool(
            name="generate_crud",
            description="Generate a complete Backpack CRUD for a model including model, controller, request, and migration files.",
            inputSchema={
                "type": "object",
                "properties": {
                    "model_name": {
                        "type": "string",
                        "description": "Name of the model (e.g., 'Product', 'User')"
                    },
                    "fields": {
                        "type": "array",
                        "description": "List of field definitions for the CRUD",
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string", "description": "Field name in snake_case"},
                                "type": {"type": "string", "description": "Backpack field type (text, textarea, number, email, password, select, date, datetime, checkbox, etc.)"},
                                "label": {"type": "string", "description": "Field label for display"},
                                "required": {"type": "boolean", "description": "Whether the field is required"}
                            },
                            "required": ["name", "type"]
                        }
                    },
                    "create_migration": {
                        "type": "boolean",
                        "description": "Whether to create a migration file",
                        "default": True
                    },
                    "create_request": {
                        "type": "boolean",
                        "description": "Whether to create a form request validation class",
                        "default": True
                    },
                    "table_name": {
                        "type": "string",
                        "description": "Custom table name (auto-generated if not provided)"
                    },
                    "route": {
                        "type": "string",
                        "description": "Custom route path (auto-generated if not provided)"
                    }
                },
                "required": ["model_name"]
            }
        ),
        Tool(
            name="list_cruds",
            description="List all Backpack CRUD controllers in the project.",
            inputSchema={
                "type": "object",
                "properties": {},
            }
        ),
        Tool(
            name="inspect_crud",
            description="Inspect a specific CRUD controller and return its configuration including fields, columns, and filters.",
            inputSchema={
                "type": "object",
                "properties": {
                    "model_name": {
                        "type": "string",
                        "description": "Name of the model to inspect (e.g., 'Product', 'User')"
                    }
                },
                "required": ["model_name"]
            }
        ),
        Tool(
            name="add_field",
            description="Add a field to an existing CRUD controller's create/update operations.",
            inputSchema={
                "type": "object",
                "properties": {
                    "model_name": {
                        "type": "string",
                        "description": "Name of the model"
                    },
                    "field": {
                        "type": "object",
                        "description": "Field definition to add",
                        "properties": {
                            "name": {"type": "string", "description": "Field name"},
                            "type": {"type": "string", "description": "Field type"},
                            "label": {"type": "string", "description": "Field label"}
                        },
                        "required": ["name", "type"]
                    }
                },
                "required": ["model_name", "field"]
            }
        ),
        Tool(
            name="add_column",
            description="Add a column to an existing CRUD controller's list operation.",
            inputSchema={
                "type": "object",
                "properties": {
                    "model_name": {
                        "type": "string",
                        "description": "Name of the model"
                    },
                    "column": {
                        "type": "object",
                        "description": "Column definition to add",
                        "properties": {
                            "name": {"type": "string", "description": "Column name"},
                            "type": {"type": "string", "description": "Column type"},
                            "label": {"type": "string", "description": "Column label"}
                        },
                        "required": ["name"]
                    }
                },
                "required": ["model_name", "column"]
            }
        ),
        Tool(
            name="run_artisan",
            description="Execute a Laravel Artisan command.",
            inputSchema={
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "Artisan command to run (e.g., 'migrate', 'backpack:build', 'cache:clear')"
                    },
                    "arguments": {
                        "type": "object",
                        "description": "Command arguments (e.g., {'name': 'Product'})"
                    },
                    "options": {
                        "type": "object",
                        "description": "Command options (e.g., {'force': true})"
                    }
                },
                "required": ["command"]
            }
        ),
        Tool(
            name="get_project_info",
            description="Get information about the detected Laravel Backpack project.",
            inputSchema={
                "type": "object",
                "properties": {},
            }
        ),
        Tool(
            name="write_file",
            description="Write content to a file in the Laravel project.",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "File path relative to project root"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to write to the file"
                    }
                },
                "required": ["path", "content"]
            }
        ),
        Tool(
            name="read_file",
            description="Read content from a file in the Laravel project.",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "File path relative to project root"
                    }
                },
                "required": ["path"]
            }
        ),
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: Any) -> list[TextContent | ImageContent | EmbeddedResource]:
    """Handle tool calls."""

    try:
        # Initialize Laravel client
        client = LaravelClient()

        # Validate project for most operations
        if name != "get_project_info":
            if not client.validate():
                return [TextContent(
                    type="text",
                    text=json.dumps(error_response("config", "Laravel Backpack project not found or invalid. Please run from within a Laravel project with Backpack installed."))
                )]

        # Route to appropriate handler
        if name == "generate_crud":
            result = await generate_crud(client, arguments)
        elif name == "list_cruds":
            result = await list_cruds(client)
        elif name == "inspect_crud":
            result = await inspect_crud(client, arguments)
        elif name == "add_field":
            result = await add_field(client, arguments)
        elif name == "add_column":
            result = await add_column(client, arguments)
        elif name == "run_artisan":
            result = await run_artisan(client, arguments)
        elif name == "get_project_info":
            result = await get_project_info(client)
        elif name == "write_file":
            result = await write_file(client, arguments)
        elif name == "read_file":
            result = await read_file(client, arguments)
        else:
            result = error_response("unknown_tool", f"Unknown tool: {name}")

        return [TextContent(type="text", text=json.dumps(result, indent=2))]

    except Exception as e:
        logger.exception(f"Error executing tool {name}: {e}")
        return [TextContent(
            type="text",
            text=json.dumps(error_response("execution", str(e)))
        )]


async def generate_crud(client: LaravelClient, arguments: Any) -> dict:
    """Generate a complete Backpack CRUD."""
    model_name = arguments.get("model_name")
    fields = arguments.get("fields", [])
    create_migration = arguments.get("create_migration", True)
    create_request = arguments.get("create_request", True)
    table_name = arguments.get("table_name")
    route = arguments.get("route")

    if not model_name:
        return error_response("validation", "model_name is required")

    # Initialize code generator
    generator = CodeGenerator()

    # Prepare options
    options = {}
    if route:
        options["route"] = route

    # Generate model
    model_result = generator.generate_model(model_name, fields, table_name, options)
    if not model_result.get("success"):
        return error_response("generation", f"Failed to generate model: {model_result.get('error')}")

    # Generate controller
    controller_result = generator.generate_controller(model_name, fields, options)
    if not controller_result.get("success"):
        return error_response("generation", f"Failed to generate controller: {controller_result.get('error')}")

    # Generate request if requested
    request_result = None
    if create_request:
        request_result = generator.generate_request(model_name, fields, options)
        if not request_result.get("success"):
            return error_response("generation", f"Failed to generate request: {request_result.get('error')}")

    # Generate migration if requested
    migration_result = None
    if create_migration:
        migration_table_name = table_name or model_name.lower() + "s"
        migration_result = generator.generate_migration(migration_table_name, fields, options)
        if not migration_result.get("success"):
            return error_response("generation", f"Failed to generate migration: {migration_result.get('error')}")

    # Write files to disk
    try:
        # Ensure directories exist
        client.ensure_directory("app/Models")
        client.ensure_directory("app/Http/Controllers/Admin")
        if create_request:
            client.ensure_directory("app/Http/Requests")
        if create_migration:
            client.ensure_directory("database/migrations")

        # Write model
        model_path = client.get_path(model_result["path"])
        with open(model_path, "w", encoding="utf-8") as f:
            f.write(model_result["content"])

        # Write controller
        controller_path = client.get_path(controller_result["path"])
        with open(controller_path, "w", encoding="utf-8") as f:
            f.write(controller_result["content"])

        # Write request
        request_path = None
        if request_result:
            request_path = client.get_path(request_result["path"])
            with open(request_path, "w", encoding="utf-8") as f:
                f.write(request_result["content"])

        # Write migration
        migration_path = None
        if migration_result:
            migration_path = client.get_path(migration_result["path"])
            with open(migration_path, "w", encoding="utf-8") as f:
                f.write(migration_result["content"])

        # Add route to routes/backpack.php
        routes_path = client.get_path("routes/backpack.php")
        if os.path.exists(routes_path):
            # Append route to file
            with open(routes_path, "a", encoding="utf-8") as f:
                route_code = f"\n// {model_name} CRUD\n"
                route_code += f"Route::crud('{route or model_name.lower()}', '{model_name}CrudController');\n"
                f.write(route_code)

        return success_response({
            "message": f"Successfully generated CRUD for {model_name}",
            "model": {
                "path": model_path,
                "filename": model_result["filename"]
            },
            "controller": {
                "path": controller_path,
                "filename": controller_result["filename"]
            },
            "request": {
                "path": request_path,
                "filename": request_result["filename"] if request_result else None
            } if request_result else None,
            "migration": {
                "path": migration_path,
                "filename": migration_result["filename"] if migration_result else None
            } if migration_result else None,
            "next_steps": [
                "1. Review the generated files",
                "2. Run migrations: php artisan migrate",
                "3. Run backpack:build: php artisan backpack:build",
                "4. Access your CRUD at /admin/" + (route or model_name.lower())
            ]
        })

    except Exception as e:
        logger.exception("Error writing CRUD files")
        return error_response("file_write", f"Failed to write files: {str(e)}")


async def list_cruds(client: LaravelClient) -> dict:
    """List all Backpack CRUD controllers."""
    try:
        controllers = client.list_controllers()

        cruds = []
        for controller in controllers:
            # Extract model name from controller name
            model_name = controller.replace("CrudController", "")

            # Get controller path
            controller_path = client.get_controller_path(model_name)

            # Parse controller to get details
            try:
                parser = PHPParser(controller_path)
                config = parser.extract_crud_config()

                cruds.append({
                    "model": model_name,
                    "controller": controller,
                    "controller_path": controller_path,
                    "route": config.get("route"),
                    "field_count": len(config.get("fields", [])),
                    "column_count": len(config.get("columns", [])),
                    "filter_count": len(config.get("filters", [])),
                })
            except Exception as e:
                logger.warning(f"Error parsing controller {controller}: {e}")
                cruds.append({
                    "model": model_name,
                    "controller": controller,
                    "controller_path": controller_path,
                    "error": str(e)
                })

        return success_response({
            "cruds": cruds,
            "total": len(cruds)
        })

    except Exception as e:
        logger.exception("Error listing CRUDs")
        return error_response("list_cruds", str(e))


async def inspect_crud(client: LaravelClient, arguments: Any) -> dict:
    """Inspect a specific CRUD controller."""
    model_name = arguments.get("model_name")

    if not model_name:
        return error_response("validation", "model_name is required")

    try:
        controller_path = client.get_controller_path(model_name)

        if not os.path.exists(controller_path):
            return error_response("not_found", f"Controller not found: {controller_path}")

        parser = PHPParser(controller_path)
        config = parser.extract_crud_config()

        return success_response({
            "model": model_name,
            "controller_path": controller_path,
            "configuration": config
        })

    except Exception as e:
        logger.exception(f"Error inspecting CRUD for {model_name}")
        return error_response("inspect_crud", str(e))


async def add_field(client: LaravelClient, arguments: Any) -> dict:
    """Add a field to a CRUD controller."""
    model_name = arguments.get("model_name")
    field = arguments.get("field")

    if not model_name:
        return error_response("validation", "model_name is required")
    if not field or not field.get("name"):
        return error_response("validation", "field.name is required")

    try:
        controller_path = client.get_controller_path(model_name)

        if not os.path.exists(controller_path):
            return error_response("not_found", f"Controller not found: {controller_path}")

        # Create backup
        backup_path = client.create_backup(controller_path)
        if not backup_path:
            return error_response("backup", "Failed to create backup")

        # Parse and modify controller
        parser = PHPParser(controller_path)

        # Add to both create and update operations
        success_create = parser.add_field_to_method("setupCreateOperation", field)
        success_update = parser.add_field_to_method("setupUpdateOperation", field)

        if not (success_create or success_update):
            return error_response("add_field", "Failed to add field to controller")

        # Save modified controller
        if not parser.save():
            return error_response("save", "Failed to save modified controller")

        return success_response({
            "message": f"Successfully added field '{field.get('name')}' to {model_name}",
            "field": field,
            "backup_path": backup_path
        })

    except Exception as e:
        logger.exception(f"Error adding field to {model_name}")
        return error_response("add_field", str(e))


async def add_column(client: LaravelClient, arguments: Any) -> dict:
    """Add a column to a CRUD controller's list operation."""
    model_name = arguments.get("model_name")
    column = arguments.get("column")

    if not model_name:
        return error_response("validation", "model_name is required")
    if not column or not column.get("name"):
        return error_response("validation", "column.name is required")

    try:
        controller_path = client.get_controller_path(model_name)

        if not os.path.exists(controller_path):
            return error_response("not_found", f"Controller not found: {controller_path}")

        # Create backup
        backup_path = client.create_backup(controller_path)
        if not backup_path:
            return error_response("backup", "Failed to create backup")

        # Parse and modify controller
        parser = PHPParser(controller_path)
        success = parser.add_column_to_method(column)

        if not success:
            return error_response("add_column", "Failed to add column to controller")

        # Save modified controller
        if not parser.save():
            return error_response("save", "Failed to save modified controller")

        return success_response({
            "message": f"Successfully added column '{column.get('name')}' to {model_name}",
            "column": column,
            "backup_path": backup_path
        })

    except Exception as e:
        logger.exception(f"Error adding column to {model_name}")
        return error_response("add_column", str(e))


async def run_artisan(client: LaravelClient, arguments: Any) -> dict:
    """Run an Artisan command."""
    command = arguments.get("command")
    arguments_dict = arguments.get("arguments", {})
    options = arguments.get("options", {})

    if not command:
        return error_response("validation", "command is required")

    try:
        runner = ArtisanRunner(client.get_absolute_path(), client.php_binary)
        result = runner.run(command, arguments_dict, options)

        if result.get("success"):
            return success_response({
                "message": f"Command '{command}' executed successfully",
                "exit_code": result.get("exit_code"),
                "stdout": result.get("stdout"),
                "stderr": result.get("stderr"),
                "command": result.get("command")
            })
        else:
            return error_response("artisan", result.get("error", result.get("stderr", "Unknown error")))

    except Exception as e:
        logger.exception(f"Error running artisan command: {e}")
        return error_response("run_artisan", str(e))


async def get_project_info(client: LaravelClient) -> dict:
    """Get Laravel project information."""
    try:
        info = client.get_project_info()
        return success_response(info)
    except Exception as e:
        logger.exception("Error getting project info")
        return error_response("project_info", str(e))


async def write_file(client: LaravelClient, arguments: Any) -> dict:
    """Write content to a file."""
    path = arguments.get("path")
    content = arguments.get("content")

    if not path:
        return error_response("validation", "path is required")
    if content is None:
        return error_response("validation", "content is required")

    try:
        # Get absolute path
        file_path = client.get_path(path)

        # Ensure directory exists
        directory = os.path.dirname(file_path)
        if directory:
            os.makedirs(directory, exist_ok=True)

        # Write file
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        return success_response({
            "message": f"Successfully wrote file: {path}",
            "path": file_path
        })

    except Exception as e:
        logger.exception(f"Error writing file {path}")
        return error_response("write_file", str(e))


async def read_file(client: LaravelClient, arguments: Any) -> dict:
    """Read content from a file."""
    path = arguments.get("path")

    if not path:
        return error_response("validation", "path is required")

    try:
        # Get absolute path
        file_path = client.get_path(path)

        # Check if file exists
        if not os.path.exists(file_path):
            return error_response("not_found", f"File not found: {path}")

        # Read file
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        return success_response({
            "path": file_path,
            "content": content
        })

    except Exception as e:
        logger.exception(f"Error reading file {path}")
        return error_response("read_file", str(e))


async def main():
    """Main entry point for the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="laravel-backpack-mcp",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                )
            )
        )


if __name__ == "__main__":
    asyncio.run(main())
