from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.valid_data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': '+'
        }
        self.invalid_data = {
            'num1': 'abc',
            'num2': 5.0,
            'operation': '/'
        }
        self.division_by_zero_data = {
            'num1': 10.0,
            'num2': 0.0,
            'operation': '/'
        }

    def test_calculation_serializer_valid_data(self):
        """Test serializer with valid data."""
        serializer = CalculationSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 5.0)
        self.assertEqual(calculation.operation, '+')
        self.assertEqual(calculation.result, 15.0)  # Expected result of addition

    def test_calculation_serializer_invalid_data_num1(self):
        """Test serializer with invalid data (invalid num1)."""
        invalid_data = {
            'num1': 'invalid',
            'num2': 5.0,
            'operation': '+'
        }
        serializer = CalculationSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)

    def test_calculation_serializer_invalid_data_num2(self):
        """Test serializer with invalid data (invalid num2)."""
        invalid_data = {
            'num1': 5.0,
            'num2': 'invalid',
            'operation': '+'
        }
        serializer = CalculationSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num2', serializer.errors)

    def test_calculation_serializer_invalid_data_operation(self):
        """Test serializer with invalid data (invalid operation)."""
        invalid_data = {
            'num1': 5.0,
            'num2': 5.0,
            'operation': 'invalid'
        }
        serializer = CalculationSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)

    def test_calculation_serializer_division_by_zero(self):
        """Test serializer with division by zero."""
        serializer = CalculationSerializer(data=self.division_by_zero_data)
        with self.assertRaises(ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        self.assertEqual(context.exception.detail, {'num2': ['Cannot divide by zero.']})

    def test_calculation_serializer_read_only_fields(self):
        """Test that result and timestamp are read-only fields."""
        serializer = CalculationSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()

        updated_data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': '+',
            'result': 999.0,
            'timestamp': '2024-01-01T00:00:00Z'
        }
        serializer = CalculationSerializer(calculation, data=updated_data)
        self.assertTrue(serializer.is_valid())
        updated_calculation = serializer.save()

        self.assertEqual(updated_calculation.result, 15.0)  # Original result is preserved.
        self.assertNotEqual(str(updated_calculation.timestamp), '2024-01-01 00:00:00+00:00')  # Original timestamp is preserved.