from rest_framework import serializers

from .models import Performance, PerformanceSchedule, Seat


class PerformanceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Performance
        fields = ["performance_id", "performance_name", "venue_name", "base_price", "genre", "performance_status"]


class PerformanceDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Performance
        fields = "__all__"


class PerformanceScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerformanceSchedule
        fields = [
            "schedule_id", "performance", "performance_date", "start_time", "end_time",
            "sale_status", "sale_start_at", "sale_end_at",
        ]


class SeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seat
        fields = ["seat_id", "schedule", "seat_number", "seat_grade", "seat_price", "seat_status"]
