<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/**
 * Class {{ migration_class_name }}
 */
return new class extends Migration
{
    /**
     * Run the migrations.
     *
     * @return void
     */
    public function up()
    {
        Schema::create('{{ table_name }}', function (Blueprint $table) {
            $table->id();
            {% for field in fields %}
            {% if field.type == 'string' %}
            $table->string('{{ field.name }}'{% if field.length is defined %}, {{ field.length }}{% endif %});
            {% elif field.type == 'text' %}
            $table->text('{{ field.name }}');
            {% elif field.type == 'integer' %}
            $table->integer('{{ field.name }}'){% if field.unsigned is defined %}->unsigned(){% endif %};
            {% elif field.type == 'bigInteger' %}
            $table->bigInteger('{{ field.name }}'){% if field.unsigned is defined %}->unsigned(){% endif %};
            {% elif field.type == 'decimal' %}
            $table->decimal('{{ field.name }}'{% if field.total is defined %}, {{ field.total }}{% endif %}{% if field.places is defined %}, {{ field.places }}{% endif %});
            {% elif field.type == 'boolean' %}
            $table->boolean('{{ field.name }}')->default(false);
            {% elif field.type == 'date' %}
            $table->date('{{ field.name }}')->nullable();
            {% elif field.type == 'datetime' %}
            $table->dateTime('{{ field.name }}')->nullable();
            {% elif field.type == 'timestamp' %}
            $table->timestamp('{{ field.name }}')->nullable();
            {% elif field.type == 'foreignId' %}
            $table->foreignId('{{ field.name }}'){% if field.constrained is defined and field.constrained %}->constrained(){% endif %};
            {% elif field.type == 'enum' %}
            $table->enum('{{ field.name }}', [{{ field.options | join(", ") | replace({"'": "\\'"}) | raw }}]);
            {% endif %}
            {% if field.nullable is defined and field.nullable %}
            $table->nullable();
            {% endif %}
            {% if field.default is defined %}
            $table->default({{ field.default }});
            {% endif %}
            {% endfor %}
            {% if uses_soft_deletes %}
            $table->softDeletes();
            {% endif %}
            $table->timestamps();
        });
    }

    /**
     * Reverse the migrations.
     *
     * @return void
     */
    public function down()
    {
        Schema::dropIfExists('{{ table_name }}');
    }
};
