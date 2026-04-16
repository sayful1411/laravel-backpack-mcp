# Laravel Backpack MCP Server

A powerful Model Context Protocol (MCP) server that enables AI assistants (like Claude) to interact with Laravel Backpack projects - generating CRUDs, inspecting projects, modifying configurations, and running Artisan commands seamlessly.

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![Laravel](https://img.shields.io/badge/Laravel-10%2B-red.svg)](https://laravel.com/)
[![Backpack](https://img.shields.io/badge/Backpack-5%2B%20%7C%207%2B-orange.svg)](https://backpackforlaravel.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## 🚀 Features

- **✨ Complete CRUD Generation**: Automatically generate models, controllers, requests, and migrations
- **🔍 Project Inspection**: List and inspect existing CRUD configurations
- **⚡ Dynamic Modifications**: Add fields and columns to existing CRUDs
- **🛠️ Artisan Integration**: Execute Laravel Artisan commands directly
- **📝 File Operations**: Read and write files within Laravel projects
- **🎯 Auto-Detection**: Automatically detects Laravel Backpack projects
- **🔒 Safe Operations**: Automatic backups before file modifications

## 📋 Requirements

- Python 3.9 or higher
- Laravel 10+ or Laravel 11+ project
- Backpack for Laravel 5.x, 6.x, or 7.x
- PHP 8.1+ (for Artisan commands)

## 🔧 Installation

### Quick Install

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/laravel-backpack-mcp.git
cd laravel-backpack-mcp

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Add to Claude Code
claude mcp add --transport stdio --scope user laravel-backpack -- \
  $(pwd)/venv/bin/python \
  $(pwd)/mcp_server.py
```

### Using Makefile (Recommended)

```bash
make setup
```

This will:
1. Create virtual environment
2. Install all dependencies
3. Copy environment configuration
4. Display installation commands

## ⚙️ Configuration

### Environment Variables

Edit `.env` file to customize behavior:

```env
# Laravel project path (optional - auto-detects from current directory)
LARAVEL_PROJECT_PATH=

# PHP binary path (optional - defaults to 'php')
PHP_BINARY=php

# Debug mode (true/false)
DEBUG=false

# Backup directory for modified files
BACKUP_DIR=.mcp_backups
```

### Auto-Detection

The server automatically detects Laravel projects by scanning upward from the current directory:
1. Looks for `artisan` file
2. Verifies `composer.json` contains `laravel/framework`
3. Checks for `vendor/backpack/` directory

## 🎯 Usage

### Available Tools

| Tool | Description | Example |
|------|-------------|---------|
| `generate_crud` | Generate complete CRUD | "Create a Product CRUD with name, price, description" |
| `list_cruds` | List all CRUDs | "Show all Backpack CRUDs" |
| `inspect_crud` | Inspect CRUD config | "Show the User CRUD configuration" |
| `add_field` | Add field to CRUD | "Add email field to User CRUD" |
| `add_column` | Add column to list | "Add created_at column to Product list" |
| `run_artisan` | Run Artisan command | "Execute php artisan migrate" |
| `get_project_info` | Get project info | "Show Laravel project details" |
| `write_file` | Write file | "Create config file" |
| `read_file` | Read file | "Show .env file" |

### Natural Language Examples

```bash
# Generate CRUD
"Create a CRUD for Lead model with name, email, and phone fields"

# List existing CRUDs
"List all Backpack CRUDs in my project"

# Inspect configuration
"Show me the configuration for the Product CRUD"

# Modify existing CRUD
"Add an email field to the User CRUD"
"Add a created_at column to the Product list"

# Run commands
"Run php artisan migrate"
"Execute backpack:build command"
"Clear all caches"
```

## 📦 Generated Files

When you generate a CRUD, the server creates:

### 1. Model (`app/Models/{ModelName}.php`)
```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\SoftDeletes;

class Product extends Model
{
    use SoftDeletes;

    protected $table = 'products';

    protected $fillable = [
        'name',
        'price',
        'description',
    ];

    protected $casts = [
        'created_at' => 'datetime',
        'updated_at' => 'datetime',
    ];
}
```

### 2. Controller (`app/Http/Controllers/Admin/{ModelName}CrudController.php`)
```php
<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\Product;
use Backpack\CRUD\app\Library\CrudPanelFacade as CRUD;

class ProductCrudController extends Controller
{
    use \Backpack\CRUD\app\Http\Controllers\Operations\ListOperation;
    use \Backpack\CRUD\app\Http\Controllers\Operations\CreateOperation;
    use \Backpack\CRUD\app\Http\Controllers\Operations\UpdateOperation;
    use \Backpack\CRUD\app\Http\Controllers\Operations\DeleteOperation;

    public function setup()
    {
        CRUD::setModel(Product::class);
        CRUD::setRoute(config('backpack.base.route_prefix') . '/product');
        CRUD::setEntityNameStrings('Product', 'Products');
    }

    protected function setupListOperation()
    {
        CRUD::column('name');
        CRUD::column('price');
        CRUD::column('description');
    }

    protected function setupCreateOperation()
    {
        CRUD::setValidation(ProductRequest::class);
        CRUD::field('name')->type('text');
        CRUD::field('price')->type('number');
        CRUD::field('description')->type('textarea');
    }

    protected function setupUpdateOperation()
    {
        $this->setupCreateOperation();
    }
}
```

### 3. Request (`app/Http/Requests/{ModelName}Request.php`)
```php
<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class ProductRequest extends FormRequest
{
    public function authorize()
    {
        return backpack_auth()->check();
    }

    public function rules()
    {
        return [
            'name' => ['required', 'max:255'],
            'price' => ['required', 'numeric'],
            'description' => ['nullable'],
        ];
    }
}
```

### 4. Migration (`database/migrations/xxxx_create_products_table.php`)
```php
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up()
    {
        Schema::create('products', function (Blueprint $table) {
            $table->id();
            $table->string('name');
            $table->decimal('price', 10, 2);
            $table->text('description')->nullable();
            $table->softDeletes();
            $table->timestamps();
        });
    }

    public function down()
    {
        Schema::dropIfExists('products');
    }
};
```

## 🎨 Supported Field Types

The server supports all Backpack field types:

### Basic Fields
- `text` - Single line text
- `textarea` - Multi-line text
- `number` - Numeric input
- `email` - Email with validation
- `password` - Password input

### Selection Fields
- `select` - Dropdown select
- `select2` - Enhanced select with search
- `select_multiple` - Multi-select dropdown
- `checkbox` - Boolean checkbox
- `radio` - Radio button group

### Date/Time Fields
- `date` - Date picker
- `datetime` - Date and time picker
- `time` - Time picker
- `timestamp` - Timestamp field

### Upload Fields
- `upload` - File upload
- `image` - Image upload with preview

### Relationship Fields
- `relationship` - Relationship field
- `BelongsTo` - Belongs to relationship
- `BelongsToMany` - Belongs to many relationship

## 🔒 Backups

The server automatically creates backups before modifying files:

- **Location**: `.mcp_backups/` in your Laravel project
- **Format**: `YYYYMMDD_HHMMSS_filename.php`
- **Purpose**: Easy rollback if needed

## 🧪 Testing

```bash
# Run all tests
make test

# Run specific test
python -m pytest tests/test_php_parser.py -v

# Run with coverage
python -m pytest --cov=. tests/
```

## 🐛 Troubleshooting

### "Laravel Backpack project not found"

**Solution:**
- Ensure you're in a Laravel project directory
- Verify Backpack is installed: `ls vendor/backpack`
- Check `artisan` file exists
- Try setting `LARAVEL_PROJECT_PATH` in `.env`

### "PHP binary not found"

**Solution:**
- Set full path to PHP: `PHP_BINARY=/usr/bin/php` in `.env`
- Verify PHP is installed: `php --version`

### "Permission denied when writing files"

**Solution:**
- Check file permissions in your Laravel project
- Ensure the project directory is writable

### MCP server not connecting

**Solution:**
- Verify virtual environment is activated
- Check dependencies are installed: `pip list`
- Review Claude Code logs for connection errors

## 📚 Advanced Usage

### Custom Field Types

You can use any Backpack field type, including premium features:

```python
generate_crud(
    model_name="Product",
    fields=[
        {"name": "name", "type": "text"},
        {"name": "description", "type": "ckeditor"},  # Premium!
        {"name": "category", "type": "relationship"},  # Premium!
    ]
)
```

### Route Customization

```python
generate_crud(
    model_name="Product",
    fields=[...],
    route="catalog/products",  # Custom route
    entity_name_singular="Catalog Item",
    entity_name_plural="Catalog Items",
)
```

### Migration Options

```python
generate_crud(
    model_name="Product",
    fields=[...],
    table_name="catalog_products",  # Custom table name
)
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Add tests for new functionality
4. Ensure all tests pass: `make test`
5. Submit a pull request

See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [MCP Python SDK](https://github.com/anthropics/python-mcp-server)
- Supports [Backpack for Laravel](https://backpackforlaravel.com/)
- Template engine powered by [Jinja2](https://jinja.palletsprojects.com/)
- Inspired by the Laravel community

## 📮 Support

- **Issues**: [GitHub Issues](https://github.com/YOUR_USERNAME/laravel-backpack-mcp/issues)
- **Discussions**: [GitHub Discussions](https://github.com/YOUR_USERNAME/laravel-backpack-mcp/discussions)
- **Documentation**: [Full Docs](https://github.com/YOUR_USERNAME/laravel-backpack-mcp/wiki)

## 🗺️ Roadmap

- [ ] Web UI for CRUD generation
- [ ] Support for Backpack addons
- [ ] CRUD templates/blueprints
- [ ] Reverse engineering (CRUD from existing DB)
- [ ] Multi-language support
- [ ] VS Code extension

## ⭐ Star History

If you find this project useful, please consider giving it a star!

---

Made with ❤️ by the Laravel community
