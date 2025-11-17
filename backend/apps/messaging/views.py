from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.exceptions import BusinessLogicError, PermissionDeniedError
from apps.accounts.models import AuditLog
from apps.accounts.utils import get_client_ip

from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer


class ConversationViewSet(viewsets.ModelViewSet):
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        Get conversations with optimized queries.
        """
        return (
            Conversation.objects.filter(participants=self.request.user)
            .distinct()
            .select_related("listing", "listing__owner")
            .prefetch_related("participants", "messages")
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context

    @action(detail=False, methods=["post"])
    def start(self, request):
        """
        Start a new conversation with another user.
        Optionally associate with a listing.
        """
        participant_id = request.data.get("participant_id")
        listing_id = request.data.get("listing_id")

        if not participant_id:
            raise BusinessLogicError("participant_id is required")

        from django.contrib.auth import get_user_model

        User = get_user_model()
        try:
            participant = User.objects.get(id=participant_id)
        except User.DoesNotExist:
            raise BusinessLogicError("User not found")

        if participant == request.user:
            raise BusinessLogicError("Cannot start conversation with yourself")

        listing = None
        if listing_id:
            from apps.listings.models import BusinessListing

            try:
                listing = BusinessListing.objects.get(id=listing_id)
            except BusinessListing.DoesNotExist:
                raise BusinessLogicError("Listing not found")

        conversation, created = Conversation.objects.get_or_create(listing=listing)
        conversation.participants.add(request.user, participant)

        serializer = self.get_serializer(conversation)
        return Response(
            serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        conversation = self.get_object()
        conversation.messages.filter(is_read=False).exclude(sender=request.user).update(
            is_read=True, read_at=timezone.now()
        )
        return Response({"status": "Messages marked as read"})


class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        conversation_id = self.kwargs.get("conversation_pk")
        return Message.objects.filter(conversation_id=conversation_id)

    def perform_create(self, serializer):
        """
        Create a message in a conversation.
        Validates user is a participant and message content.
        """
        conversation_id = self.kwargs.get("conversation_pk")
        try:
            conversation = Conversation.objects.get(id=conversation_id)
        except Conversation.DoesNotExist:
            raise BusinessLogicError("Conversation not found")

        if self.request.user not in conversation.participants.all():
            raise PermissionDeniedError("Not a participant in this conversation")

        content = serializer.validated_data.get("content", "").strip()
        if not content:
            raise BusinessLogicError("Message content cannot be empty")

        if len(content) > 5000:
            raise BusinessLogicError("Message content exceeds 5000 character limit")

        message = serializer.save(conversation=conversation, sender=self.request.user)

        conversation.updated_at = timezone.now()
        conversation.save(update_fields=["updated_at"])

        AuditLog.objects.create(
            user=self.request.user,
            action="create",
            resource_type="message",
            resource_id=str(message.id),
            details={"conversation_id": str(conversation.id)},
            ip_address=get_client_ip(self.request),
        )

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None, conversation_pk=None):
        message = self.get_object()
        if message.sender == request.user:
            return Response({"status": "Cannot mark own message as read"})

        message.is_read = True
        message.read_at = timezone.now()
        message.save()
        return Response({"status": "Message marked as read"})

