# Changelog

All notable changes to the Laravel Backpack MCP Server will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial release of Laravel Backpack MCP Server
- Complete CRUD generation (models, controllers, requests, migrations)
- Project inspection and CRUD listing
- Field and column modification capabilities
- Artisan command integration
- File read/write operations
- Automatic project detection
- Backup system for file modifications
- Support for Backpack v5.x, v6.x, and v7.x
- Comprehensive test suite
- Makefile for convenient commands
- Installation script for easy setup

## [1.0.0] - 2025-01-16

### Added
- MCP server implementation with 9 tools
- `generate_crud` - Generate complete Backpack CRUDs
- `list_cruds` - List all CRUD controllers
- `inspect_crud` - Inspect CRUD configurations
- `add_field` - Add fields to existing CRUDs
- `add_column` - Add columns to list operations
- `run_artisan` - Execute Laravel Artisan commands
- `get_project_info` - Get project information
- `write_file` - Write files to project
- `read_file` - Read files from project

### Features
- Auto-detection of Laravel Backpack projects
- PHP parsing engine for CRUD configuration
- Jinja2-based code generation
- Support for all Backpack field types
- Automatic backup creation
- Comprehensive error handling
- Detailed logging capabilities

### Documentation
- Comprehensive README with examples
- Installation guide
- Troubleshooting section
- Contributing guidelines
- MIT License

### Testing
- Unit tests for PHP parser
- Unit tests for code generator
- Integration tests for CRUD generation
- Test coverage for all major components

## [Future Releases]

### Planned Features
- [ ] Web UI for CRUD generation
- [ ] Support for Backpack addons
- [ ] CRUD templates/blueprints
- [ ] Reverse engineering (CRUD from existing database)
- [ ] Multi-language support
- [ ] VS Code extension
- [ ] CLI interface
- [ ] Configuration file support
- [ ] Advanced relationship handling
- [ ] Migration rollback support
- [ ] Seeder generation
- [ ] Factory generation

---

## Version Format

- **[Unreleased]** - Changes currently in development
- **[1.0.0]** - Initial stable release
- **[1.0.1]** - Patch releases (bug fixes)
- **[1.1.0]** - Minor releases (new features, backward compatible)
- **[2.0.0]** - Major releases (breaking changes)

## Types of Changes

- **Added** - New features
- **Changed** - Changes to existing functionality
- **Deprecated** - Soon-to-be removed features
- **Removed** - Removed features
- **Fixed** - Bug fixes
- **Security** - Security vulnerability fixes
