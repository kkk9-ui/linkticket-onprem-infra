from rest_framework import serializers

from .models import DigitalCollectible, Event, EventReward

# 이벤트 카테고리별 고정 설명 문구 (데모 프로젝트라 이벤트별 개별 입력 대신 카테고리 기준으로 고정)
EVENT_TYPE_DESCRIPTIONS = {
    "PREORDER": "지금, 가장 특별한 가격으로 공연을 만나보세요! 기간 내 예매 시 다양한 할인 혜택을 드립니다.",
    "MEMBERSHIP": "멤버십 회원만을 위한 다양한 혜택과 선예매 기회를 드립니다.",
    "PROMO": "함께할수록 더 즐거운 공연, 지금 확인해보세요!",
    "SNS": "공연장의 뜨거운 순간을 공유하고 푸짐한 선물을 받아보세요!",
    "FAN": "공연 티켓 예매하고 아티스트와 가까워질 특별한 기회!",
    "PARTNER": "다양한 제휴사와 함께하는 특별한 할인 혜택을 만나보세요!",
}


class EventSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "event_id", "performance", "event_name", "event_type",
            "event_start", "event_end", "event_status", "image_url", "description",
        ]

    def get_image_url(self, obj):
        return f"/nfs-storage/events/{obj.event_id}.jpg"

    def get_description(self, obj):
        return EVENT_TYPE_DESCRIPTIONS.get(obj.event_type, "")


class EventRewardSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventReward
        fields = ["reward_id", "event", "member", "reward_type", "reward_value", "reward_detail", "issued_at"]


class DigitalCollectibleSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = DigitalCollectible
        fields = [
            "collectible_id", "collectible_name", "collectible_code",
            "collectible_status", "issued_at", "image_url",
        ]

    def get_image_url(self, obj):
        return f"/nfs-storage/nft/{obj.collectible_id}.jpg"