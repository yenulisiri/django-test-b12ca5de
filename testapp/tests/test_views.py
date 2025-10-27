from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        self.calculation1 = Calculation.objects.create(num1=10.0, num2=5.0, operation='+', result=15.0)
        self.calculation2 = Calculation.objects.create(num1=20.0, num2=5.0, operation='-', result=15.0)

    def test_calculation_list_get(self):
        """Test GET requests to CalculationList endpoint."""
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # Check that both calculations are returned
        self.assertEqual(response.data[0]['num1'], 10.0)
        self.assertEqual(response.data[1]['num2'], 5.0)

    def test_calculation_list_post_valid(self):
        """Test POST requests to CalculationList endpoint with valid data."""
        url = reverse('calculation-list')
        data = {'num1': 7.5, 'num2': 2.5, 'operation': '*'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 3)  # Check that a new calculation is created
        self.assertEqual(response.data['result'], 18.75)  # Check that the result is correct.

    def test_calculation_list_post_invalid(self):
        """Test POST requests to CalculationList endpoint with invalid data."""
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 2.5, 'operation': '*'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)  # Check that the error is related to num1

    def test_calculation_detail_get_existing(self):
        """Test GET requests to CalculationDetail endpoint with a valid ID."""
        url = reverse('calculation-detail', args=[self.calculation1.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 10.0)

    def test_calculation_detail_get_nonexistent(self):
        """Test GET requests to CalculationDetail endpoint with an invalid ID."""
        url = reverse('calculation-detail', args=[999])  # Non-existent ID
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_calculation_detail_put_valid(self):
        """Test PUT requests to CalculationDetail endpoint with valid data."""
        url = reverse('calculation-detail', args=[self.calculation1.pk])
        data = {'num1': 12.0, 'num2': 6.0, 'operation': '/'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 2.0) # Confirm calculation

        updated_calculation = Calculation.objects.get(pk=self.calculation1.pk)
        self.assertEqual(updated_calculation.num1, 12.0)

    def test_calculation_detail_put_invalid(self):
        """Test PUT requests to CalculationDetail endpoint with invalid data."""
        url = reverse('calculation-detail', args=[self.calculation1.pk])
        data = {'num1': 'invalid', 'num2': 6.0, 'operation': '/'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_calculation_detail_delete_existing(self):
        """Test DELETE requests to CalculationDetail endpoint with a valid ID."""
        url = reverse('calculation-detail', args=[self.calculation1.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 1)  # One calculation should be deleted

    def test_calculation_detail_delete_nonexistent(self):
        """Test DELETE requests to CalculationDetail endpoint with an invalid ID."""
        url = reverse('calculation-detail', args=[999])  # Non-existent ID
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_clear_calculator_post(self):
        """Test POST request to ClearCalculator endpoint."""
        url = reverse('clear-calculator')
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0) #All calculations should be deleted.

    def test_addition_positive_numbers(self):
        """TC-FR001-POS-001: Successfully add two positive floating-point numbers and persist sum"""
        url = reverse('calculation-list')  # Assuming calculation-list handles addition
        data = {'num1': 5.5, 'num2': 3.2, 'operation': '+'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 8.7)
        self.assertEqual(Calculation.objects.last().result, 8.7)

    def test_addition_negative_and_zero(self):
        """TC-FR001-POS-002: Add negative float and zero, persist sum, maintain precision"""
        url = reverse('calculation-list')
        data = {'num1': -7.3, 'num2': 0.0, 'operation': '+'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -7.3)
        self.assertEqual(Calculation.objects.last().result, -7.3)

    def test_addition_reject_non_float(self):
        """TC-FR001-NEG-001: Reject non-floating-point input values and prevent state change"""
        url = reverse('calculation-list')
        data = {'num1': 'invalid_text', 'num2': 10.0, 'operation': '+'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_addition_reject_missing_parameter(self):
        """TC-FR001-NEG-002: Reject requests with missing required parameters and prevent state change"""
        url = reverse('calculation-list')
        data = {'num1': 5.0, 'operation': '+'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def get_subtraction_url(self):
        return reverse('calculation-list')

    def test_subtraction_positive_numbers(self):
        """SUB_POS_001: Perform Standard Floating-Point Subtraction and Persist Result"""
        url = self.get_subtraction_url()
        data = {'num1': 10.5, 'num2': 3.2, 'operation': '-'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.3)
        self.assertEqual(Calculation.objects.last().result, 7.3)

    def test_subtraction_negative_and_zero_results(self):
        """SUB_POS_002: Perform Floating-Point Subtraction with Negative and Zero Results, Persist Last Value"""
        url = self.get_subtraction_url()
        data1 = {'num1': 5.0, 'num2': 12.5, 'operation': '-'}
        response1 = self.client.post(url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response1.data['result'], -7.5)

        data2 = {'num1': 7.0, 'num2': 7.0, 'operation': '-'}
        response2 = self.client.post(url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response2.data['result'], 0.0)

        self.assertEqual(Calculation.objects.last().result, 0.0)

    def test_subtraction_reject_non_numeric_operands(self):
        """SUB_NEG_001: Reject Subtraction Request with Non-Numeric Operands"""
        url = self.get_subtraction_url()
        data1 = {'num1': 10.5, 'num2': "invalid_text", 'operation': '-'}
        response1 = self.client.post(url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_400_BAD_REQUEST)

        data2 = {'num1': "not_a_number", 'num2': 5.0, 'operation': '-'}
        response2 = self.client.post(url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_400_BAD_REQUEST)

    def test_subtraction_reject_missing_operands(self):
        """SUB_NEG_002: Reject Subtraction Request with Missing Required Operands"""
        url = self.get_subtraction_url()
        data1 = {'num1': 20.0, 'operation': '-'}
        response1 = self.client.post(url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response1.data)

        data2 = {'num2': 5.0, 'operation': '-'}
        response2 = self.client.post(url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response2.data)

    def get_multiplication_url(self):
        return reverse('calculation-list')  # Assuming the main list view handles all operations

    def test_multiplication_positive_numbers(self):
        """FR-003-POS-001: Successfully calculate and persist positive floating-point product"""
        url = self.get_multiplication_url()
        data = {'num1': 2.5, 'num2': 3.0, 'operation': '*'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.5)
        self.assertEqual(Calculation.objects.last().result, 7.5)

    def test_multiplication_negative_and_zero(self):
        """FR-003-POS-002: Successfully calculate and persist product with negative and zero floating-point operands"""
        url = self.get_multiplication_url()
        data1 = {'num1': -2.0, 'num2': 4.0, 'operation': '*'}
        response1 = self.client.post(url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response1.data['result'], -8.0)
        self.assertEqual(Calculation.objects.last().result, -8.0)

        data2 = {'num1': 0.0, 'num2': 100.0, 'operation': '*'}
        response2 = self.client.post(url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response2.data['result'], 0.0)
        self.assertEqual(Calculation.objects.last().result, 0.0)

    def test_multiplication_reject_non_numeric(self):
         """FR-003-NEG-001: Reject non-numeric operand input"""
         url = self.get_multiplication_url()
         data = {'num1': "invalid_num", 'num2': 3.0, 'operation': '*'}
         response = self.client.post(url, data, format='json')
         self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
         self.assertIn('num1', response.data)

    def test_multiplication_reject_missing_operand(self):
         """FR-003-NEG-002: Reject request with missing required operand"""
         url = self.get_multiplication_url()
         data = {'num1': 2.5, 'operation': '*'}  # Missing num2
         response = self.client.post(url, data, format='json')
         self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
         self.assertIn('num2', response.data)

    def get_division_url(self):
        return reverse('calculation-list')

    def test_division_positive_numbers(self):
        """FR-004-POS-001: Successfully perform division and persist quotient for positive floats"""
        url = self.get_division_url()
        data = {'num1': 10.0, 'num2': 2.0, 'operation': '/'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(Calculation.objects.last().result, 5.0)

    def test_division_negative_and_decimal(self):
        """FR-004-POS-002: Correctly perform division and persist quotient for negative and decimal floats"""
        url = self.get_division_url()
        data = {'num1': -7.5, 'num2': 2.5, 'operation': '/'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -3.0)
        self.assertEqual(Calculation.objects.last().result, -3.0)

    def test_division_reject_division_by_zero(self):
        """FR-004-NEG-001: Reject division by zero and prevent state change"""
        url = self.get_division_url()
        data = {'num1': 5.0, 'num2': 0.0, 'operation': '/'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)
        self.assertEqual(Calculation.objects.count(), 2) # Ensure no new calculation has been saved, and the count is same as the setUp.

    def test_division_reject_non_numeric(self):
        """FR-004-NEG-002: Reject non-numeric input for numerator and prevent state change"""
        url = self.get_division_url()
        data = {'num1': "invalid_string", 'num2': 2.0, 'operation': '/'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_clear_calculator_endpoint(self):
        """ClearCalculator APIView successfully clears all calculator history."""
        url = reverse("clear-calculator")
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_list_calculations_endpoint(self):
        """CalculationList APIView returns all calculations."""
        url = reverse("calculation-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # Assuming setUp creates two calculations.

    def test_calculation_detail_endpoint(self):
        """CalculationDetail APIView returns a single calculation."""
        url = reverse("calculation-detail", args=[self.calculation1.pk])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["num1"], self.calculation1.num1)