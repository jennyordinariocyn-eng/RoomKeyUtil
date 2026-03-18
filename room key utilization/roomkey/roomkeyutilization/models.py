from django.db import models
from django.conf import settings
from django.utils import timezone


class Room(models.Model):
    BUILDING_CHOICES = [
        ('ramon_magsaysay', 'Ramon Magsaysay Building'),
        ('room_it', 'Room IT Building'),
    ]
    
    ROOM_TYPE_CHOICES = [
        ('lab', 'Laboratory'),
        ('lec', 'Lecture Room'),
        ('office', 'Office'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('maintenance', 'Under Maintenance'),
        ('reserved', 'Reserved'),
    ]

    room_no = models.CharField(max_length=64, unique=True)
    building = models.CharField(max_length=20, choices=BUILDING_CHOICES, default='ramon_magsaysay')
    room_type = models.CharField(max_length=16, choices=ROOM_TYPE_CHOICES, default='other')
    capacity = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.room_no} - {self.get_building_display()} ({self.get_room_type_display()})"
    
    def current_schedule(self):
        """Get current active schedule for this room"""
        now = timezone.now()
        for schedule in self.schedules.all():
            if schedule.occurs_now(now):
                return schedule
        return None
    
    def update_status_from_keys(self):
        """Update room status based on current key borrowing activity"""
        # Get all keys for this room
        room_keys = self.keys.all()
        if not room_keys.exists():
            return
        
        # Check if any keys are currently borrowed
        borrowed_keys = room_keys.filter(status=Key.STATUS_BORROWED)
        if borrowed_keys.exists():
            # Room is occupied when any key is borrowed
            if self.status != 'occupied':
                self.status = 'occupied'
                self.save()
                # Create history entry
                RoomHistory.objects.create(
                    room=self,
                    action='occupied',
                    notes=f'Room automatically marked as occupied - {borrowed_keys.count()} key(s) borrowed'
                )
        else:
            # No keys borrowed, check if room should be available
            maintenance_keys = room_keys.filter(status=Key.STATUS_MAINTENANCE)
            if maintenance_keys.exists():
                if self.status != 'maintenance':
                    self.status = 'maintenance'
                    self.save()
                    RoomHistory.objects.create(
                        room=self,
                        action='maintenance',
                        notes=f'Room automatically marked as under maintenance - {maintenance_keys.count()} key(s) in maintenance'
                    )
            else:
                # All keys available, room should be available too
                if self.status in ['occupied', 'maintenance']:
                    self.status = 'available'
                    self.save()
                    RoomHistory.objects.create(
                        room=self,
                        action='available',
                        notes='Room automatically marked as available - all keys returned'
                    )


class Key(models.Model):
	STATUS_AVAILABLE = 'available'
	STATUS_BORROWED = 'borrowed'
	STATUS_OVERDUE = 'overdue'
	STATUS_MAINTENANCE = 'maintenance'

	STATUS_CHOICES = [
		(STATUS_AVAILABLE, 'Available'),
		(STATUS_BORROWED, 'Borrowed'),
		(STATUS_OVERDUE, 'Overdue'),
		(STATUS_MAINTENANCE, 'Under Maintenance'),
	]

	code = models.CharField(max_length=64, unique=True)
	room = models.ForeignKey(Room, null=True, blank=True, on_delete=models.SET_NULL, related_name='keys')
	status = models.CharField(max_length=24, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)
	last_updated = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"{self.code} ({self.get_status_display()})"
	
	def save(self, *args, **kwargs):
		# Check if status is changing
		old_status = None
		if self.pk:
			try:
				old_status = Key.objects.get(pk=self.pk).status
			except Key.DoesNotExist:
				pass
		
		super().save(*args, **kwargs)
		
		# If status changed and key has a room, update room status
		if old_status != self.status and self.room:
			self.room.update_status_from_keys()


class Instructor(models.Model):
	name = models.CharField(max_length=200)
	department = models.CharField(max_length=200, blank=True)
	email = models.EmailField(blank=True)
	phone = models.CharField(max_length=20, blank=True)

	def __str__(self):
		return self.name


class Schedule(models.Model):
	"""Instructor schedule for a room and subject.

	Days are stored as a simple comma-separated string (e.g. "Mon,Wed") for simplicity.
	"""
	instructor = models.ForeignKey(Instructor, on_delete=models.CASCADE, related_name='schedules')
	subject = models.CharField(max_length=200, blank=True)
	room = models.ForeignKey(Room, null=True, blank=True, on_delete=models.SET_NULL, related_name='schedules')
	days = models.CharField(max_length=80, help_text='Comma-separated days (e.g. Mon,Wed,Tue)')
	start_time = models.TimeField()
	end_time = models.TimeField()

	class Meta:
		ordering = ['room', 'start_time']

	def __str__(self):
		return f"{self.instructor} — {self.subject} @ {self.room} ({self.days} {self.start_time}-{self.end_time})"

	def occurs_now(self, when=None):
		"""Return True if this schedule is active at given datetime (or now).

		This is a convenience method used by monitoring logic.
		"""
		if when is None:
			when = timezone.localtime()
		# Simple weekday name check
		weekday = when.strftime('%a')  # e.g. Mon, Tue
		if weekday not in [d.strip() for d in self.days.split(',') if d.strip()]:
			return False
		now_time = when.time()
		return self.start_time <= now_time <= self.end_time


class TransactionLog(models.Model):
	STATUS_BORROWED = 'borrowed'
	STATUS_RETURNED = 'returned'
	STATUS_OVERDUE = 'overdue'

	STATUS_CHOICES = [
		(STATUS_BORROWED, 'Borrowed'),
		(STATUS_RETURNED, 'Returned'),
		(STATUS_OVERDUE, 'Overdue'),
	]

	key = models.ForeignKey(Key, on_delete=models.PROTECT, related_name='transactions')
	room = models.ForeignKey(Room, null=True, blank=True, on_delete=models.SET_NULL)
	instructor = models.ForeignKey(Instructor, null=True, blank=True, on_delete=models.SET_NULL)
	borrower_name = models.CharField(max_length=100, blank=True, help_text="Name of the person borrowing the key")
	borrowed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='handled_transactions')
	borrowed_at = models.DateTimeField(default=timezone.now)
	returned_at = models.DateTimeField(null=True, blank=True)
	status = models.CharField(max_length=24, choices=STATUS_CHOICES, default=STATUS_BORROWED)

	class Meta:
		ordering = ['-borrowed_at']

	def __str__(self):
		return f"{self.key} — {self.status} @ {self.borrowed_at:%Y-%m-%d %H:%M}"

	def mark_returned(self, handler=None):
		self.returned_at = timezone.now()
		self.status = self.STATUS_RETURNED
		if handler:
			self.borrowed_by = handler
		self.save()
		# update key status
		self.key.status = Key.STATUS_AVAILABLE
		self.key.save()
		# automatically update room status
		if self.room:
			self.room.update_status_from_keys()
	
	def save(self, *args, **kwargs):
		is_new = self.pk is None
		super().save(*args, **kwargs)
		# Update room status when transaction is created (borrowed)
		if is_new and self.status == self.STATUS_BORROWED and self.room:
			self.room.update_status_from_keys()
class RoomHistory(models.Model):
	"""Track room usage history and status changes"""
	room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='history')
	instructor = models.ForeignKey(Instructor, null=True, blank=True, on_delete=models.SET_NULL)
	schedule = models.ForeignKey(Schedule, null=True, blank=True, on_delete=models.SET_NULL)
	action = models.CharField(max_length=50)  # 'occupied', 'vacated', 'maintenance', 'reserved'
	timestamp = models.DateTimeField(default=timezone.now)
	notes = models.TextField(blank=True)
	created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

	class Meta:
		ordering = ['-timestamp']

	def __str__(self):
		return f"{self.room.room_no} - {self.action} @ {self.timestamp:%Y-%m-%d %H:%M}"
