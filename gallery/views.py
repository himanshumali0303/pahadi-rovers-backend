from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from api.permissions import OwnerOrReadOnly

from .models import GalleryImage
from .serializers import GalleryImageSerializer


class GalleryImageListCreateView(APIView):
    permission_classes = [OwnerOrReadOnly]

    def get(self, request):
        images = GalleryImage.objects.all()
        if not request.user.is_superuser:
            images = images.filter(is_active=True)
        serializer = GalleryImageSerializer(images, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = GalleryImageSerializer(data=request.data)

        if serializer.is_valid():
            image = serializer.save()
            return Response(
                GalleryImageSerializer(image).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class GalleryImageDetailView(APIView):
    permission_classes = [OwnerOrReadOnly]

    def get_object(self, request, pk):
        images = GalleryImage.objects.all()
        if not request.user.is_superuser:
            images = images.filter(is_active=True)
        return get_object_or_404(images, pk=pk)

    def get(self, request, pk):
        image = self.get_object(request, pk)
        serializer = GalleryImageSerializer(image)
        return Response(serializer.data)

    def patch(self, request, pk):
        image = self.get_object(request, pk)

        serializer = GalleryImageSerializer(
            image,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(
                GalleryImageSerializer(image).data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, pk):
        image = self.get_object(request, pk)
        image.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )
