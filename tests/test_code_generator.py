"""
Unit tests for Code Generator.
"""

import unittest
import os
from code_generator import CodeGenerator


class TestCodeGenerator(unittest.TestCase):
    """Test code generation functionality."""

    def setUp(self):
        """Set up test fixtures."""
        # Use the actual project template directory
        import os
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        template_dir = os.path.join(project_root, "templates")
        self.generator = CodeGenerator(template_dir)

    def test_generate_model(self):
        """Test model generation."""
        fields = [
            {"name": "name", "type": "text", "label": "Name"},
            {"name": "email", "type": "email", "label": "Email"},
        ]

        result = self.generator.generate_model("User", fields)

        self.assertTrue(result["success"])
        self.assertIn("class User", result["content"])
        self.assertIn("protected $fillable", result["content"])
        self.assertEqual(result["filename"], "User.php")

    def test_generate_controller(self):
        """Test controller generation."""
        fields = [
            {"name": "name", "type": "text", "label": "Name"},
        ]

        result = self.generator.generate_controller("Product", fields)

        self.assertTrue(result["success"])
        self.assertIn("class ProductCrudController", result["content"])
        self.assertIn("setupListOperation", result["content"])
        self.assertIn("setupCreateOperation", result["content"])
        self.assertEqual(result["filename"], "ProductCrudController.php")

    def test_generate_request(self):
        """Test request validation generation."""
        fields = [
            {"name": "email", "type": "email", "label": "Email", "required": True},
        ]

        result = self.generator.generate_request("User", fields)

        self.assertTrue(result["success"])
        self.assertIn("class UserRequest", result["content"])
        self.assertIn("rules()", result["content"])
        self.assertIn("'email' => [", result["content"])
        self.assertEqual(result["filename"], "UserRequest.php")

    def test_generate_migration(self):
        """Test migration generation."""
        fields = [
            {"name": "name", "type": "text"},
            {"name": "is_active", "type": "checkbox"},
        ]

        result = self.generator.generate_migration("products", fields)

        self.assertTrue(result["success"])
        self.assertIn("Schema::create('products'", result["content"])
        self.assertIn("$table->string('name')", result["content"])
        self.assertIn("$table->boolean('is_active')", result["content"])
        self.assertTrue(result["filename"].endswith("_create_products_table.php"))

    def test_to_table_name(self):
        """Test table name generation."""
        self.assertEqual(self.generator._to_table_name("User"), "users")
        self.assertEqual(self.generator._to_table_name("Product"), "products")
        self.assertEqual(self.generator._to_table_name("OrderItem"), "order_items")

    def test_to_route(self):
        """Test route path generation."""
        self.assertEqual(self.generator._to_route("Product"), "product")
        self.assertEqual(self.generator._to_route("OrderItem"), "order-item")

    def test_get_migration_type(self):
        """Test migration type mapping."""
        self.assertEqual(self.generator._get_migration_type("text"), "string")
        self.assertEqual(self.generator._get_migration_type("number"), "integer")
        self.assertEqual(self.generator._get_migration_type("checkbox"), "boolean")
        self.assertEqual(self.generator._get_migration_type("datetime"), "datetime")


if __name__ == "__main__":
    unittest.main()
