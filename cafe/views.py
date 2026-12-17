from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from api.permissions import OwnerOrReadOnly
from .models import CafeCategory, CafeImage, CafeMenuItem
from .serializers import (
    CafeCategorySerializer,
    CafeImageSerializer,
    CafeMenuItemSerializer,
)

class CafeCategoryListCreateView(APIView):
    permission_classes = [OwnerOrReadOnly]
    # GET /api/cafe/categories/
    def get(self, request):

        categories = CafeCategory.objects.all()
        if not request.user.is_superuser:
            categories = categories.filter(is_active=True)
        categories = categories.prefetch_related(
            "items__images"
        )

        serializer = CafeCategorySerializer(
            categories,
            many=True,
            context={"request": request},
        )

        return Response(serializer.data)

    # POST /api/cafe/categories/
    def post(self, request):

        serializer = CafeCategorySerializer(
            data=request.data
        )

        if serializer.is_valid():

            category = serializer.save()

            return Response(
                CafeCategorySerializer(
                    category,
                    context={"request": request},
                ).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class CafeCategoryDetailView(APIView):
    permission_classes = [OwnerOrReadOnly]
    def get_object(self, request, pk):
        categories = CafeCategory.objects.prefetch_related(
                "items__images"
            )
        if not request.user.is_superuser:
            categories = categories.filter(is_active=True)
        return get_object_or_404(categories, pk=pk)

    # GET /api/cafe/categories/<category_id>/
    def get(self, request, pk):
        
        category = self.get_object(request, pk)

        serializer = CafeCategorySerializer(
            category,
            context={"request": request},
        )

        return Response(serializer.data)

    # PATCH /api/cafe/categories/<category_id>/
    def patch(self, request, pk):

        category = self.get_object(request, pk)

        serializer = CafeCategorySerializer(
            category,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                CafeCategorySerializer(
                    category,
                    context={"request": request},
                ).data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # DELETE /api/cafe/categories/<category_id>/
    def delete(self, request, pk):

        category = self.get_object(request, pk)

        category.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


class CafeMenuItemListCreateView(APIView):
    permission_classes = [OwnerOrReadOnly]
    # GET /api/cafe/categories/<category_id>/items/
    def get(self, request, category_id):

        categories = CafeCategory.objects.all()
        if not request.user.is_superuser:
            categories = categories.filter(is_active=True)
        category = get_object_or_404(categories, id=category_id)
        items = category.items.all()
        if not request.user.is_superuser:
            items = items.filter(is_available=True)
        items = items.prefetch_related(
            "images"
        )

        serializer = CafeMenuItemSerializer(
            items,
            many=True
        )

        return Response(serializer.data)

    # POST /api/cafe/categories/<category_id>/items/
    def post(self, request, category_id):

        category = get_object_or_404(
            CafeCategory,
            id=category_id
        )

        serializer = CafeMenuItemSerializer(
            data=request.data
        )

        if serializer.is_valid():

            item = serializer.save(
                category=category
            )

            return Response(
                CafeMenuItemSerializer(
                    item
                ).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class CafeMenuItemDetailView(APIView):
    permission_classes = [OwnerOrReadOnly]
    def get_object(
        self,
        request,
        category_id,
        item_id
    ):

        categories = CafeCategory.objects.all()
        items = CafeMenuItem.objects.all()
        if not request.user.is_superuser:
            categories = categories.filter(is_active=True)
            items = items.filter(is_available=True)
        category = get_object_or_404(categories, id=category_id)
        return get_object_or_404(items, id=item_id, category=category)

    # GET /api/cafe/categories/<category_id>/items/<item_id>/
    def get(
        self,
        request,
        category_id,
        item_id
    ):

        item = self.get_object(
            request,
            category_id,
            item_id
        )

        serializer = CafeMenuItemSerializer(
            item
        )

        return Response(serializer.data)

    # PATCH /api/cafe/categories/<category_id>/items/<item_id>/
    def patch(
        self,
        request,
        category_id,
        item_id
    ):

        item = self.get_object(
            request,
            category_id,
            item_id
        )

        serializer = CafeMenuItemSerializer(
            item,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # DELETE /api/cafe/categories/<category_id>/items/<item_id>/
    def delete(
        self,
        request,
        category_id,
        item_id
    ):

        item = self.get_object(
            request,
            category_id,
            item_id
        )

        item.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


class CafeMenuItemImageListCreateView(APIView):
    permission_classes = [OwnerOrReadOnly]

    def get_item(self, request, item_id, category_id=None):

        items = CafeMenuItem.objects.all()

        if category_id is not None:
            items = items.filter(
                category_id=category_id
            )
        if not request.user.is_superuser:
            items = items.filter(
                is_available=True,
                category__is_active=True,
            )

        return get_object_or_404(
            items,
            id=item_id
        )

    # GET /api/cafe/categories/<category_id>/items/<item_id>/images/
    # GET /api/cafe/items/<item_id>/images/
    def get(self, request, item_id, category_id=None):

        item = self.get_item(request, item_id, category_id)

        images = item.images.all()

        serializer = CafeImageSerializer(
            images,
            many=True
        )

        return Response(serializer.data)

    # POST /api/cafe/categories/<category_id>/items/<item_id>/images/
    # POST /api/cafe/items/<item_id>/images/
    def post(self, request, item_id, category_id=None):

        item = self.get_item(request, item_id, category_id)

        serializer = CafeImageSerializer(
            data=request.data
        )

        if serializer.is_valid():

            image = serializer.save(
                item=item
            )

            return Response(
                CafeImageSerializer(
                    image
                ).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # PATCH /api/cafe/categories/<category_id>/items/<item_id>/images/<image_id>/
    # PATCH /api/cafe/items/<item_id>/images/<image_id>/
    def patch(
        self,
        request,
        item_id,
        image_id,
        category_id=None
    ):

        item = self.get_item(request, item_id, category_id)

        image = get_object_or_404(
            CafeImage,
            id=image_id,
            item=item
        )

        serializer = CafeImageSerializer(
            image,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # DELETE /api/cafe/categories/<category_id>/items/<item_id>/images/<image_id>/
    # DELETE /api/cafe/items/<item_id>/images/<image_id>/
    def delete(
        self,
        request,
        item_id,
        image_id,
        category_id=None
    ):

        item = self.get_item(request, item_id, category_id)

        image = get_object_or_404(
            CafeImage,
            id=image_id,
            item=item
        )

        image.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )