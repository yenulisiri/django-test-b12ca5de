from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer
from rest_framework import permissions

class CalculationList(APIView):
    """
    List all calculations, or create a new calculation.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, format=None):
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)

    def post(self, request, format=None):
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CalculationDetail(APIView):
    """
    Retrieve, update or delete a calculation instance.
    """
    permission_classes = [permissions.AllowAny]

    def get_object(self, pk):
        try:
            return Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            return None

    def get(self, request, pk, format=None):
        calculation = self.get_object(pk)
        if calculation:
            serializer = CalculationSerializer(calculation)
            return Response(serializer.data)
        return Response(status=status.HTTP_404_NOT_FOUND)

    def put(self, request, pk, format=None):
        calculation = self.get_object(pk)
        if not calculation:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = CalculationSerializer(calculation, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None):
        calculation = self.get_object(pk)
        if not calculation:
            return Response(status=status.HTTP_404_NOT_FOUND)

        calculation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class ClearCalculator(APIView):
    """
    Clears all calculator history
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request, format=None):
        Calculation.objects.all().delete()
        return Response({"status": "Calculator history cleared"}, status=status.HTTP_204_NO_CONTENT)