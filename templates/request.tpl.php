<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;
use Illuminate\Contracts\Validation\Validator;
use Illuminate\Http\Exceptions\HttpResponseException;

/**
 * Class {{ request_name }}
 *
 * Validation rules for {{ model_name }} CRUD operations.
 */
class {{ request_name }} extends FormRequest
{
    /**
     * Determine if the user is authorized to make this request.
     *
     * @return bool
     */
    public function authorize()
    {
        // Only allow updates if the user is logged in
        return backpack_auth()->check();
    }

    /**
     * Get the validation rules that apply to the request.
     *
     * @return array<string, \Illuminate\Contracts\Validation\ValidationRule|array|string>
     */
    public function rules()
    {
        return [
            {% for field in validation_rules %}
            '{{ field.name }}' => [
                {% for rule in field.rules %}
                '{{ rule }}',
                {% endfor %}
            ],
            {% endfor %}
        ];
    }

    /**
     * Get the validation attributes that apply to the request.
     *
     * @return array<string, string>
     */
    public function attributes()
    {
        return [
            {% for field in validation_rules %}
            '{{ field.name }}' => '{{ field.label | default(field.name | capitalize) }}',
            {% endfor %}
        ];
    }

    /**
     * Get the validation messages that apply to the request.
     *
     * @return array<string, string>
     */
    public function messages()
    {
        return [
            {% for field in custom_messages %}
            {% for message in field.messages %}
            '{{ field.name }}.{{ message.rule }}' => '{{ message.text }}',
            {% endfor %}
            {% endfor %}
        ];
    }

    /**
     * Handle a failed validation attempt.
     *
     * @param  \Illuminate\Contracts\Validation\Validator  $validator
     * @return void
     *
     * @throws \Illuminate\Http\Exceptions\HttpResponseException
     */
    protected function failedValidation(Validator $validator)
    {
        throw new HttpResponseException(response()->json([
            'success' => false,
            'message' => 'Validation errors',
            'errors' => $validator->errors(),
        ], 422));
    }
}
