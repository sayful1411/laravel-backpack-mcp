<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\{{ model_name }};
use Backpack\CRUD\app\Library\CrudPanel\CrudPanelFacade as CRUD;

/**
 * Class {{ controller_name }}
 * @package App\Http\Controllers\Admin
 * @property-read \Backpack\CRUD\app\Library\CrudPanel\CrudPanel $crud
 */
class {{ controller_name }} extends Controller
{
    use \Backpack\CRUD\app\Http\Controllers\Operations\ListOperation;
    use \Backpack\CRUD\app\Http\Controllers\Operations\CreateOperation { store as traitStore; }
    use \Backpack\CRUD\app\Http\Controllers\Operations\UpdateOperation { update as traitUpdate; }
    use \Backpack\CRUD\app\Http\Controllers\Operations\DeleteOperation;
    use \Backpack\CRUD\app\Http\Controllers\Operations\ShowOperation;

    /**
     * Configure the CrudPanel object. Apply settings to all operations.
     *
     * @return void
     */
    public function setup()
    {
        CRUD::setModel({{ model_name }}::class);
        CRUD::setRoute(config('backpack.base.route_prefix') . '/{{ route_path }}');
        CRUD::setEntityNameStrings('{{ entity_name_singular }}', '{{ entity_name_plural }}');
    }

    /**
     * Define what happens when the List operation is loaded.
     *
     * @see  https://backpackforlaravel.com/docs/crud-operation-list-entries
     * @return void
     */
    protected function setupListOperation()
    {
        {% for column in columns %}
        CRUD::column('{{ column.name }}')
            {% if column.label is defined %}->label('{{ column.label }}'){% endif %}
            {% if column.type is defined %}->type('{{ column.type }}'){% endif %}
            {% if column.search_logic is defined %}->searchLogic('{{ column.search_logic }}'){% endif %}
            {% if column.orderable is defined %}->orderable({{ column.orderable | lower }}){% endif %}
            {% if column.order_by is defined %}->orderBy('{{ column.order_by }}'){% endif %}
            ;
        {% endfor %}
    }

    /**
     * Define what happens when the Create operation is loaded.
     *
     * @see https://backpackforlaravel.com/docs/crud-operation-create
     * @return void
     */
    protected function setupCreateOperation()
    {
        CRUD::setValidation({{ request_name }}::class);

        {% for field in fields %}
        CRUD::field('{{ field.name }}')
            {% if field.label is defined %}->label('{{ field.label }}'){% endif %}
            {% if field.type is defined %}->type('{{ field.type }}'){% endif %}
            {% if field.placeholder is defined %}->placeholder('{{ field.placeholder }}'){% endif %}
            {% if field.default is defined %}->default('{{ field.default }}'){% endif %}
            {% if field.hint is defined %}->hint('{{ field.hint }}'){% endif %}
            {% if field.required is defined %}->required({{ field.required | lower }}){% endif %}
            {% if field.readonly is defined %}->readonly({{ field.readonly | lower }}){% endif %}
            {% if field.options is defined %}->options({{ field.options | raw }}){% endif %}
            {% if field.allows_null is defined %}->allows_null({{ field.allows_null | lower }}){% endif %}
            {% if field.entity is defined %}->entity('{{ field.entity }}'){% endif %}
            {% if field.attribute is defined %}->attribute('{{ field.attribute }}'){% endif %}
            {% if field.model is defined %}->model('{{ field.model }}'){% endif %}
            ;
        {% endfor %}
    }

    /**
     * Define what happens when the Update operation is loaded.
     *
     * @see https://backpackforlaravel.com/docs/crud-operation-update
     * @return void
     */
    protected function setupUpdateOperation()
    {
        $this->setupCreateOperation();
    }
}
