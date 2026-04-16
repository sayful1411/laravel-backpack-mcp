"""
Unit tests for PHP Parser.
"""

import unittest
import tempfile
import os
from php_parser import PHPParser


class TestPHPParser(unittest.TestCase):
    """Test PHP parsing functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def _create_test_controller(self, content):
        """Create a test controller file."""
        path = os.path.join(self.temp_dir, "TestCrudController.php")
        with open(path, "w") as f:
            f.write(content)
        return path

    def test_extract_class_name(self):
        """Test extracting class name from controller."""
        content = """<?php

namespace App\\Http\\Controllers\\Admin;

use App\\Http\\Controllers\\Controller;

class ProductCrudController extends Controller
{
    // ...
}
"""
        path = self._create_test_controller(content)
        parser = PHPParser(path)
        class_name = parser._extract_class_name()
        self.assertEqual(class_name, "ProductCrudController")

    def test_extract_model(self):
        """Test extracting model name."""
        content = """<?php
class ProductCrudController extends Controller
{
    public function setup()
    {
        $this->crud->setModel(\\App\\Models\\Product::class);
    }
}
"""
        path = self._create_test_controller(content)
        parser = PHPParser(path)
        model = parser._extract_model()
        self.assertEqual(model, "Product")

    def test_extract_route(self):
        """Test extracting route."""
        content = """<?php
class ProductCrudController extends Controller
{
    public function setup()
    {
        $this->crud->setRoute('admin/product');
    }
}
"""
        path = self._create_test_controller(content)
        parser = PHPParser(path)
        route = parser._extract_route()
        self.assertEqual(route, "admin/product")

    def test_parse_field_array(self):
        """Test parsing PHP array syntax."""
        content = """<?php
class ProductCrudController extends Controller
{
    protected function setupCreateOperation()
    {
        $this->crud->addField(['name' => 'name', 'type' => 'text', 'label' => 'Name']);
    }
}
"""
        path = self._create_test_controller(content)
        parser = PHPParser(path)
        config = parser.extract_crud_config()
        self.assertEqual(len(config["fields"]), 1)
        self.assertEqual(config["fields"][0]["name"], "name")
        self.assertEqual(config["fields"][0]["type"], "text")

    def test_parse_chained_call(self):
        """Test parsing chained method calls."""
        content = """<?php
class ProductCrudController extends Controller
{
    protected function setupCreateOperation()
    {
        $this->crud->addField(
            [
                'name' => 'description',
                'type' => 'textarea',
                'label' => 'Description'
            ]
        );
    }
}
"""
        path = self._create_test_controller(content)
        parser = PHPParser(path)
        config = parser.extract_crud_config()
        self.assertEqual(len(config["fields"]), 1)
        self.assertEqual(config["fields"][0]["name"], "description")
        self.assertEqual(config["fields"][0]["type"], "textarea")


if __name__ == "__main__":
    unittest.main()
