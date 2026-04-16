<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
{% if uses_soft_deletes %}
use Illuminate\Database\Eloquent\SoftDeletes;
{% endif %}

/**
 * Class {{ model_name }}
 *
 * @property {{ id_type }} $id
{% for field in fields %}
 * @property string ${{ field.name }}
{% endfor %}
{% if uses_timestamps %}
 * @property \Carbon\Carbon $created_at
 * @property \Carbon\Carbon $updated_at
{% endif %}
{% if uses_soft_deletes %}
 * @property \Carbon\Carbon $deleted_at
{% endif %}
 *
 * @mixin \Eloquent
 */
class {{ model_name }} extends Model
{
    {% if uses_soft_deletes %}
    use SoftDeletes;
    {% endif %}

    /**
     * The table associated with the model.
     *
     * @var string
     */
    protected $table = '{{ table_name }}';

    /**
     * The attributes that are mass assignable.
     *
     * @var array<int, string>
     */
    protected $fillable = [
        {% for field in fillable_fields %}
        '{{ field.name }}',
        {% endfor %}
    ];

    /**
     * The attributes that should be cast.
     *
     * @var array<string, string>
     */
    protected $casts = [
        {% if uses_timestamps %}
        'created_at' => 'datetime',
        'updated_at' => 'datetime',
        {% endif %}
        {% if uses_soft_deletes %}
        'deleted_at' => 'datetime',
        {% endif %}
        {% for field in cast_fields %}
        '{{ field.name }}' => '{{ field.cast_type }}',
        {% endfor %}
    ];

    {% if has_relationships %}
    /**
     * Relationships
     */

    {% for relationship in relationships %}
    /**
     * Get the {{ relationship.related_name }} for the {{ model_name }}.
     */
    public function {{ relationship.method_name }}()
    {
        return $this->{{ relationship.type }}({{ relationship.related_model }}::class{% if relationship.foreign_key is defined %}, '{{ relationship.foreign_key }}'{% endif %});
    }

    {% endfor %}
    {% endif %}
}
