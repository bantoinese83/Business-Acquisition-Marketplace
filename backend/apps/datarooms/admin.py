from django.contrib import admin

from .models import DataRoom, DataRoomAccess, DataRoomDocument


@admin.register(DataRoom)
class DataRoomAdmin(admin.ModelAdmin):
    list_display = ["listing", "is_active", "created_at"]
    list_filter = ["is_active", "created_at"]


@admin.register(DataRoomAccess)
class DataRoomAccessAdmin(admin.ModelAdmin):
    list_display = ["data_room", "user", "granted_by", "is_active", "granted_at"]
    list_filter = ["is_active", "granted_at"]


@admin.register(DataRoomDocument)
class DataRoomDocumentAdmin(admin.ModelAdmin):
    list_display = ["name", "data_room", "document_type", "uploaded_by", "uploaded_at"]
    list_filter = ["document_type", "uploaded_at"]
