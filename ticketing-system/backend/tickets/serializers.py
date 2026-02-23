from rest_framework import serializers
from .models import Category, Ticket, TicketHistory
from accounts.serializers import UserSerializer


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'description', 'created_at', 'created_by')
        read_only_fields = ('created_at', 'created_by')


class TicketHistorySerializer(serializers.ModelSerializer):
    user_username = serializers.SerializerMethodField(read_only=True)

    def get_user_username(self, obj):
        return obj.user.username if obj.user else None

    class Meta:
        model = TicketHistory
        fields = ('id', 'user_username', 'action', 'field_name', 'old_value', 'new_value', 'timestamp')


class TicketSerializer(serializers.ModelSerializer):
    created_by_detail = UserSerializer(source='created_by', read_only=True)
    assigned_to_detail = UserSerializer(source='assigned_to', read_only=True, allow_null=True)
    category_name = serializers.SerializerMethodField(read_only=True)

    def get_category_name(self, obj):
        return obj.category.name if obj.category else None

    class Meta:
        model = Ticket
        fields = (
            'id', 'title', 'description', 'priority', 'status',
            'category', 'category_name', 'created_by', 'created_by_detail',
            'assigned_to', 'assigned_to_detail', 'assigned_by', 'assigned_at',
            'created_at', 'updated_at', 'resolved_at',
        )
        read_only_fields = (
            'created_by', 'assigned_to', 'assigned_by', 'assigned_at',
            'created_at', 'updated_at', 'resolved_at',
        )


class TicketCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ('title', 'description', 'priority', 'category')

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class TicketUpdateSerializer(serializers.ModelSerializer):
    """Partial update: title, description, priority (creator or admin)."""
    class Meta:
        model = Ticket
        fields = ('title', 'description', 'priority')

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class TicketStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Ticket.Status.choices)


class TicketAssignSerializer(serializers.Serializer):
    assigned_to_id = serializers.IntegerField()

    def validate_assigned_to_id(self, value):
        from accounts.models import User
        if not User.objects.filter(pk=value, role=User.Role.SUPPORT, is_active=True).exists():
            raise serializers.ValidationError('Invalid support agent.')
        return value


class TicketCategorySerializer(serializers.Serializer):
    category_id = serializers.IntegerField(required=False, allow_null=True)

    def validate_category_id(self, value):
        if value is None:
            return value
        if not Category.objects.filter(pk=value).exists():
            raise serializers.ValidationError('Invalid category.')
        return value
