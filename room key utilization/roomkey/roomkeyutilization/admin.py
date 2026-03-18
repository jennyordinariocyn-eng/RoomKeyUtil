from django.contrib import admin
from . import models


@admin.register(models.Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_no', 'building', 'room_type', 'capacity', 'status')
    search_fields = ('room_no',)
    list_filter = ('building', 'room_type', 'status')
@admin.register(models.Key)
class KeyAdmin(admin.ModelAdmin):
	list_display = ('code', 'room', 'status', 'last_updated')
	search_fields = ('code',)
	list_filter = ('status', 'room')


@admin.register(models.Instructor)
class InstructorAdmin(admin.ModelAdmin):
	list_display = ('name', 'department', 'email', 'phone')
	search_fields = ('name', 'department', 'email')


@admin.register(models.Schedule)
class ScheduleAdmin(admin.ModelAdmin):
	list_display = ('instructor', 'subject', 'room', 'days', 'start_time', 'end_time')
	search_fields = ('instructor__name', 'subject')
	list_filter = ('room',)


@admin.register(models.TransactionLog)
class TransactionLogAdmin(admin.ModelAdmin):
	list_display = ('key', 'status', 'borrowed_by', 'borrowed_at', 'returned_at')
	search_fields = ('key__code', 'borrowed_by__username')
	list_filter = ('status',)


@admin.register(models.RoomHistory)
class RoomHistoryAdmin(admin.ModelAdmin):
	list_display = ('room', 'action', 'instructor', 'timestamp', 'created_by')
	search_fields = ('room__room_no', 'action', 'instructor__name')
	list_filter = ('action', 'timestamp')

