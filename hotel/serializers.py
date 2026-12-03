from rest_framework import serializers
from .models import Room, Guest, Booking

class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = '__all__'

class GuestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Guest
        fields = '__all__'
        extra_kwargs = {
            'user': {'read_only': True}
        }

class BookingSerializer(serializers.ModelSerializer):
    # Для чтения (GET) показываем вложенные данные
    room_details = RoomSerializer(source='room', read_only=True)
    guest_details = GuestSerializer(source='guest', read_only=True)

    class Meta:
        model = Booking
        fields = '__all__'
        # Для записи (POST) используем только ID
        extra_kwargs = {
            'room': {'write_only': True},
            'guest': {'write_only': True},
        }

    def validate(self, data):
        # Берем даты из запроса, а если их нет (при PATCH) — из существующей записи
        check_in = data.get('check_in', getattr(self.instance, 'check_in', None))
        check_out = data.get('check_out', getattr(self.instance, 'check_out', None))

        if check_in and check_out and check_in >= check_out:
            raise serializers.ValidationError("Дата выезда должна быть позже даты заезда.")
        return data
