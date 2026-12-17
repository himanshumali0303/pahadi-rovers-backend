from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from api.permissions import OwnerOrReadOnly
from .models import Testimonial
from .serializers import TestimonialSerializer


class TestimonialListCreateView(APIView):
    permission_classes = [OwnerOrReadOnly]

    def get(self, request):
        testimonials = Testimonial.objects.all()
        if not request.user.is_superuser:
            testimonials = testimonials.filter(is_active=True)

        serializer = TestimonialSerializer(
            testimonials,
            many=True
        )

        return Response(serializer.data)

    def post(self, request):
        if not request.user.is_authenticated:
            return Response(
                {"message": "Authentication required."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        serializer = TestimonialSerializer(
            data=request.data
        )

        if serializer.is_valid():
            testimonial = serializer.save(
                user=request.user
            )

            return Response(
                TestimonialSerializer(testimonial).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class TestimonialDetailView(APIView):
    permission_classes = [OwnerOrReadOnly]

    def get_object(self, request, pk):
        testimonials = Testimonial.objects.all()
        if not request.user.is_superuser:
            testimonials = testimonials.filter(is_active=True)
        return get_object_or_404(testimonials, pk=pk)

    def get(self, request, pk):
        testimonial = self.get_object(request, pk)

        serializer = TestimonialSerializer(
            testimonial
        )

        return Response(serializer.data)

    def patch(self, request, pk):
        testimonial = self.get_object(request, pk)

        serializer = TestimonialSerializer(
            testimonial,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()

            return Response(
                TestimonialSerializer(testimonial).data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, pk):
        testimonial = self.get_object(request, pk)

        testimonial.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )
