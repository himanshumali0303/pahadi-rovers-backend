from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from api.permissions import OwnerOrReadOnly
from .models import Room, RoomFacility, RoomImage
from .serializers import RoomSerializer, RoomFacilitySerializer, RoomImageSerializer


class RoomListCreateView(APIView):
    permission_classes = [OwnerOrReadOnly]
    def get(self, request):
        rooms = Room.objects.all()
        if not request.user.is_superuser:
            rooms = rooms.filter(is_active=True)
        rooms = rooms.prefetch_related(
            "facilities",
            "images"
        )
        
        # Filters
        max_guests = request.query_params.get("max_guests")
        bedrooms = request.query_params.get("bedrooms")
        bathrooms = request.query_params.get("bathrooms")
        min_price = request.query_params.get("min_price")
        max_price = request.query_params.get("max_price")

        if max_guests:
            rooms = rooms.filter(max_guests__gte=max_guests)

        if bedrooms:
            rooms = rooms.filter(bedrooms=bedrooms)

        if bathrooms:
            rooms = rooms.filter(bathrooms=bathrooms)

        if min_price:
            rooms = rooms.filter(price__gte=min_price)

        if max_price:
            rooms = rooms.filter(price__lte=max_price)

        serializer = RoomSerializer(
            rooms,
            many=True,
            context={"request": request}
        )

        return Response(serializer.data)

    def post(self, request):
        serializer = RoomSerializer(
            data=request.data,
            context={"request": request}
        )

        if serializer.is_valid():
            room = serializer.save()

            return Response(
                RoomSerializer(
                    room,
                    context={"request": request}
                ).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class RoomDetailView(APIView):
    permission_classes = [OwnerOrReadOnly]
    def get_object(self, request, slug):
        rooms = Room.objects.prefetch_related(
                "facilities",
                "images"
            )
        if not request.user.is_superuser:
            rooms = rooms.filter(is_active=True)
        return get_object_or_404(rooms, slug=slug)

    # GET /api/rooms/<slug>/
    def get(self, request, slug):
        room = self.get_object(request, slug)

        serializer = RoomSerializer(
            room,
            context={"request": request}
        )

        return Response(serializer.data)

    # PATCH /api/rooms/<slug>/
    def patch(self, request, slug):
        room = self.get_object(request, slug)

        serializer = RoomSerializer(
            room,
            data=request.data,
            partial=True,
            context={"request": request}
        )

        if serializer.is_valid():
            serializer.save()

            return Response(
                RoomSerializer(
                    room,
                    context={"request": request}
                ).data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # DELETE /api/rooms/<slug>/
    def delete(self, request, slug):
        room = self.get_object(request, slug)

        room.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )
    
    
class RoomFacilityListCreateView(APIView):
    permission_classes = [OwnerOrReadOnly]
    def get(self, request, room_id):
        room = self.get_room(request, room_id)

        facilities = room.facilities.all()

        serializer = RoomFacilitySerializer(
            facilities,
            many=True
        )

        return Response(serializer.data)

    def post(self, request, room_id):
        room = get_object_or_404(Room, id=room_id)

        serializer = RoomFacilitySerializer(
            data=request.data
        )

        if serializer.is_valid():
            facility = serializer.save(room=room)

            return Response(
                RoomFacilitySerializer(facility).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    @staticmethod
    def get_room(request, room_id):
        rooms = Room.objects.all()
        if not request.user.is_superuser:
            rooms = rooms.filter(is_active=True)
        return get_object_or_404(rooms, id=room_id)
        
    def patch(self, request, room_id, facility_id):
        room = get_object_or_404(
            Room,
            id=room_id
        )

        facility = get_object_or_404(
            RoomFacility,
            id=facility_id,
            room=room
        )

        serializer = RoomFacilitySerializer(
            facility,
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

    def delete(self, request, room_id, facility_id):
        room = get_object_or_404(
            Room,
            id=room_id
        )

        facility = get_object_or_404(
            RoomFacility,
            id=facility_id,
            room=room
        )

        facility.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )      
        
        
        
class RoomImageListCreateView(APIView):
    permission_classes = [OwnerOrReadOnly]
    def get(self, request, room_id):
        room = RoomFacilityListCreateView.get_room(request, room_id)

        images = room.images.all()

        serializer = RoomImageSerializer(
            images,
            many=True
        )

        return Response(serializer.data)

    def post(self, request, room_id):
        room = get_object_or_404(
            Room,
            id=room_id
        )

        serializer = RoomImageSerializer(
            data=request.data
        )

        if serializer.is_valid():
            image = serializer.save(room=room)

            return Response(
                RoomImageSerializer(image).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def patch(self, request, room_id, image_id):
        room = get_object_or_404(
            Room,
            id=room_id
        )

        image = get_object_or_404(
            RoomImage,
            id=image_id,
            room=room
        )

        serializer = RoomImageSerializer(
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

    def delete(self, request, room_id, image_id):
        room = get_object_or_404(
            Room,
            id=room_id
        )

        image = get_object_or_404(
            RoomImage,
            id=image_id,
            room=room
        )

        image.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )        
          