from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = '__all__'
        read_only_fields = ['result', 'timestamp']

    def validate(self, data):
        """
        Check that num1 and num2 are valid numbers and operation is valid.
        """
        if not isinstance(data.get('num1'), (int, float)):
            raise serializers.ValidationError({"num1": "Must be a number."})
        if not isinstance(data.get('num2'), (int, float)):
            raise serializers.ValidationError({"num2": "Must be a number."})
        if data.get('operation') not in ['+', '-', '*', '/']:
            raise serializers.ValidationError({"operation": "Must be one of: +, -, *, /"})
        return data

    def create(self, validated_data):
        num1 = validated_data['num1']
        num2 = validated_data['num2']
        operation = validated_data['operation']

        if operation == '+':
            result = num1 + num2
        elif operation == '-':
            result = num1 - num2
        elif operation == '*':
            result = num1 * num2
        elif operation == '/':
            if num2 == 0:
                raise serializers.ValidationError({"num2": "Cannot divide by zero."})
            result = num1 / num2
        else:
            raise serializers.ValidationError({"operation": "Invalid operation."})

        validated_data['result'] = result
        return Calculation.objects.create(**validated_data)