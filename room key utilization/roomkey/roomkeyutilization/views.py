from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView as AuthLoginView, LogoutView as AuthLogoutView
from django.contrib import messages
from django.urls import reverse_lazy
from django.contrib.auth import logout as auth_logout
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import models
from .forms import CreateUserForm, RoomForm, KeyForm, InstructorForm, ScheduleForm, BorrowForm, ReturnForm
from django.contrib.auth.decorators import user_passes_test
from django.contrib.sessions.models import Session
from django.utils import timezone
from . import models as rk_models
from django.http import HttpResponse
from django.db.models import Count
from datetime import timedelta, datetime
from django.template.loader import get_template
from io import BytesIO
import json
import pytz


def home(request):
	# kept for compatibility; redirect to login/home
	return redirect('home')


@login_required
def dashboard(request):
	"""Modern dashboard with live schedule view and role-based interfaces."""
	user = request.user
	groups = [g.name for g in user.groups.all()]
	now = timezone.now()
	is_admin = 'Administrator' in groups or user.is_superuser
	
	# Common data for both admin and OJT
	User = get_user_model()
	total_users = User.objects.count()
	rooms_count = rk_models.Room.objects.count()
	keys_count = rk_models.Key.objects.count()
	borrowed_count = rk_models.Key.objects.filter(status=rk_models.Key.STATUS_BORROWED).count()
	available_count = rk_models.Key.objects.filter(status=rk_models.Key.STATUS_AVAILABLE).count()
	overdue_count = rk_models.Key.objects.filter(status=rk_models.Key.STATUS_OVERDUE).count()
	
	# Today's schedule grouped by room
	today_schedules = rk_models.Schedule.objects.select_related('instructor', 'room').all()
	rooms_with_schedules = {}
	
	for schedule in today_schedules:
		room = schedule.room
		if room not in rooms_with_schedules:
			# Check if any key for this room is borrowed
			borrowed_key = rk_models.Key.objects.filter(
				room=room, 
				status=rk_models.Key.STATUS_BORROWED
			).first()
			
			# Get the latest transaction for this room to find who borrowed it
			current_transaction = None
			if borrowed_key:
				current_transaction = rk_models.TransactionLog.objects.filter(
					key=borrowed_key,
					status=rk_models.TransactionLog.STATUS_BORROWED
				).order_by('-borrowed_at').first()
			
			rooms_with_schedules[room] = {
				'room': room,
				'schedules': [],
				'current_status': 'occupied' if borrowed_key else 'available',
				'current_instructor': current_transaction.instructor if current_transaction else None,
				'borrowed_by': current_transaction.borrower_name if current_transaction else None,
				'borrowed_at': current_transaction.borrowed_at if current_transaction else None,
				'next_schedule': None
			}
		
		# Determine schedule status
		status = 'upcoming'
		if schedule.occurs_now(now):
			status = 'active'
			# Only override if not already occupied by borrowed key
			if rooms_with_schedules[room]['current_status'] != 'occupied':
				rooms_with_schedules[room]['current_status'] = 'occupied'
				rooms_with_schedules[room]['current_instructor'] = schedule.instructor
		elif now.time() > schedule.end_time:
			status = 'completed'
		
		# Check if key is borrowed for this room
		key_status = 'available'
		borrowed_key = rk_models.Key.objects.filter(
			room=room, 
			status=rk_models.Key.STATUS_BORROWED
		).first()
		if borrowed_key:
			key_status = 'borrowed'
		
		rooms_with_schedules[room]['schedules'].append({
			'schedule': schedule,
			'status': status,
			'key_status': key_status
		})
	
	# Convert to list and sort by room number
	rooms_schedule_list = list(rooms_with_schedules.values())
	rooms_schedule_list.sort(key=lambda x: x['room'].room_no if x['room'] else '')
	
	# Recent transactions
	recent_transactions = rk_models.TransactionLog.objects.select_related(
		'key', 'room', 'instructor', 'borrowed_by'
	).order_by('-borrowed_at')[:10]
	
	# Currently borrowed keys
	borrowed_keys = rk_models.TransactionLog.objects.filter(
		status=rk_models.TransactionLog.STATUS_BORROWED
	).select_related('key', 'room', 'instructor', 'borrowed_by').order_by('-borrowed_at')
	
	active_sessions = Session.objects.filter(expire_date__gt=now).count()
	
	if is_admin:
		# Admin dashboard - comprehensive data with analytics
		recent_users = User.objects.order_by('-date_joined')[:6]
		transactions_count = rk_models.TransactionLog.objects.count()
		
		# Analytics: Time-based data
		today = now.date()
		this_week_start = today - timedelta(days=today.weekday())
		this_month_start = today.replace(day=1)
		last_week_start = this_week_start - timedelta(days=7)
		last_month_start = (this_month_start - timedelta(days=1)).replace(day=1)
		
		# Transaction trends
		today_transactions = rk_models.TransactionLog.objects.filter(borrowed_at__date=today).count()
		this_week_transactions = rk_models.TransactionLog.objects.filter(borrowed_at__date__gte=this_week_start).count()
		this_month_transactions = rk_models.TransactionLog.objects.filter(borrowed_at__date__gte=this_month_start).count()
		last_week_transactions = rk_models.TransactionLog.objects.filter(
			borrowed_at__date__gte=last_week_start,
			borrowed_at__date__lt=this_week_start
		).count()
		last_month_transactions = rk_models.TransactionLog.objects.filter(
			borrowed_at__date__gte=last_month_start,
			borrowed_at__date__lt=this_month_start
		).count()
		
		# Calculate percentage changes
		week_change = ((this_week_transactions - last_week_transactions) / max(last_week_transactions, 1)) * 100 if last_week_transactions > 0 else 0
		month_change = ((this_month_transactions - last_month_transactions) / max(last_month_transactions, 1)) * 100 if last_month_transactions > 0 else 0
		
		# Room utilization analytics
		room_usage_stats = rk_models.TransactionLog.objects.filter(
			borrowed_at__date__gte=this_month_start
		).values('room__room_no', 'room__building').annotate(
			usage_count=Count('id')
		).order_by('-usage_count')[:5]
		
		# Instructor activity analytics
		instructor_stats = rk_models.TransactionLog.objects.filter(
			borrowed_at__date__gte=this_month_start
		).values('instructor__name').annotate(
			activity_count=Count('id')
		).order_by('-activity_count')[:5]
		
		# Peak hours analysis (last 30 days)
		last_30_days = today - timedelta(days=30)
		hourly_usage = {}
		for i in range(24):
			hourly_usage[i] = rk_models.TransactionLog.objects.filter(
				borrowed_at__date__gte=last_30_days,
				borrowed_at__hour=i
			).count()
		
		# Find peak hour
		peak_hour = max(hourly_usage, key=hourly_usage.get) if hourly_usage else 0
		peak_hour_count = hourly_usage.get(peak_hour, 0)
		
		# Daily pattern for the week
		daily_pattern = []
		for i in range(7):
			day_date = this_week_start + timedelta(days=i)
			day_count = rk_models.TransactionLog.objects.filter(borrowed_at__date=day_date).count()
			daily_pattern.append({
				'date': day_date,
				'day_name': day_date.strftime('%A'),
				'count': day_count,
				'is_today': day_date == today
			})
		
		# Average utilization metrics
		avg_daily_usage = this_month_transactions / max((today - this_month_start).days + 1, 1)
		utilization_rate = (borrowed_count / max(keys_count, 1)) * 100
		
		# Status distribution for pie chart
		status_distribution = {
			'available': available_count,
			'borrowed': borrowed_count,
			'overdue': overdue_count
		}
		
		context = {
			'is_admin': is_admin,
			'total_users': total_users,
			'rooms_count': rooms_count,
			'keys_count': keys_count,
			'borrowed_count': borrowed_count,
			'available_count': available_count,
			'overdue_count': overdue_count,
			'active_sessions': active_sessions,
			'rooms_schedule': rooms_schedule_list,
			'recent_transactions': recent_transactions,
			'borrowed_keys': borrowed_keys,
			'current_time': now,
			'recent_users': recent_users,
			'transactions_count': transactions_count,
			# Analytics data
			'today_transactions': today_transactions,
			'this_week_transactions': this_week_transactions,
			'this_month_transactions': this_month_transactions,
			'week_change': round(week_change, 1),
			'month_change': round(month_change, 1),
			'room_usage_stats': room_usage_stats,
			'instructor_stats': instructor_stats,
			'peak_hour': peak_hour,
			'peak_hour_count': peak_hour_count,
			'daily_pattern': daily_pattern,
			'avg_daily_usage': round(avg_daily_usage, 1),
			'utilization_rate': round(utilization_rate, 1),
			'status_distribution': status_distribution,
			'hourly_usage': json.dumps(list(hourly_usage.values())),
			'hourly_labels': json.dumps([f'{i}:00' for i in range(24)]),
		}
		return render(request, 'roomkeyutilization/admin_dashboard.html', context)
	else:
		# User dashboard - simplified data focused on current operations
		# Get only current/upcoming schedules for simple view
		current_schedules = []
		for room_data in rooms_schedule_list:
			for item in room_data['schedules']:
				if item['status'] in ['active', 'upcoming']:
					current_schedules.append({
						'schedule': item['schedule'],
						'status': item['status'],
						'key_status': item['key_status'],
						'room': room_data['room']
					})
		
		context = {
			'is_admin': is_admin,
			'borrowed_count': borrowed_count,
			'available_count': available_count,
			'overdue_count': overdue_count,
			'today_schedule': current_schedules,
			'borrowed_keys': borrowed_keys,
			'current_time': now,
		}
		return render(request, 'roomkeyutilization/user_dashboard.html', context)


def is_administrator(user):
	return user.is_superuser or user.groups.filter(name='Administrator').exists()


@login_required
@user_passes_test(is_administrator)
def rooms_list(request):
    # Update all room statuses before displaying the list
    for room in rk_models.Room.objects.all():
        room.update_status_from_keys()
    
    building_filter = request.GET.get('building', 'all')
    
    if building_filter == 'all':
        rooms = rk_models.Room.objects.all().order_by('building', 'room_no')
    else:
        rooms = rk_models.Room.objects.filter(building=building_filter).order_by('room_no')
    
    # Helper function to get room status and occupancy data
    def get_room_occupancy_data(room):
        # Safety check - ensure room exists and has valid data
        if not room or not room.pk:
            return None
            
        try:
            # Ensure room status is up to date based on key activities
            room.update_status_from_keys()
            room.refresh_from_db()  # Reload from database to get updated status
            
            # Check if any keys for this room are currently borrowed
            borrowed_key = rk_models.Key.objects.filter(room=room, status=rk_models.Key.STATUS_BORROWED).first()
            
            # Get key counts for status determination
            key_counts = {
                'total': room.keys.count(),
                'borrowed': room.keys.filter(status=rk_models.Key.STATUS_BORROWED).count(),
                'maintenance': room.keys.filter(status=rk_models.Key.STATUS_MAINTENANCE).count(),
                'available': room.keys.filter(status=rk_models.Key.STATUS_AVAILABLE).count(),
            }
            
            if borrowed_key:
                # Get the most recent transaction for this key
                recent_transaction = rk_models.TransactionLog.objects.filter(
                    key=borrowed_key, 
                    status=rk_models.TransactionLog.STATUS_BORROWED
                ).order_by('-borrowed_at').first()
                
                return {
                    'room': room,
                    'is_occupied': True,
                    'room_status': room.status,
                    'room_status_display': room.get_status_display(),
                    'current_instructor': recent_transaction.instructor if recent_transaction else None,
                    'borrowed_by': recent_transaction.borrower_name if recent_transaction else None,
                    'borrowed_at': recent_transaction.borrowed_at if recent_transaction else None,
                    'key_counts': key_counts,
                }
            else:
                return {
                    'room': room,
                    'is_occupied': False,
                    'room_status': room.status,
                    'room_status_display': room.get_status_display(),
                    'current_instructor': None,
                    'borrowed_by': None,
                    'borrowed_at': None,
                    'key_counts': key_counts,
                }
        except Exception as e:
            # Log error and return safe default
            print(f"Error getting occupancy data for room {room}: {e}")
            return {
                'room': room,
                'is_occupied': False,
                'current_instructor': None,
                'borrowed_by': None,
                'borrowed_at': None,
            }
    
    # Group rooms by building for display with occupancy data
    ramon_rooms_queryset = rk_models.Room.objects.filter(building='ramon_magsaysay').order_by('room_no')
    ramon_rooms = [room_data for room_data in [get_room_occupancy_data(room) for room in ramon_rooms_queryset] if room_data is not None]
    
    it_rooms_queryset = rk_models.Room.objects.filter(building='room_it').order_by('room_no')
    it_rooms = [room_data for room_data in [get_room_occupancy_data(room) for room in it_rooms_queryset] if room_data is not None]
    
    # For all rooms display (when filtering)
    rooms_with_occupancy = [room_data for room_data in [get_room_occupancy_data(room) for room in rooms] if room_data is not None]
    
    context = {
        'rooms': rooms_with_occupancy,
        'ramon_rooms': ramon_rooms,
        'it_rooms': it_rooms,
        'building_filter': building_filter,
        'buildings': rk_models.Room.BUILDING_CHOICES,
    }
    return render(request, 'roomkeyutilization/rooms_list.html', context)
@login_required
@user_passes_test(is_administrator)
def room_create(request):
	if request.method == 'POST':
		form = RoomForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, 'Room created')
			return redirect('rooms_list')
	else:
		form = RoomForm()
	return render(request, 'roomkeyutilization/room_form.html', {'form': form})


@login_required
@user_passes_test(is_administrator)
def room_edit(request, pk):
	room = rk_models.Room.objects.get(pk=pk)
	if request.method == 'POST':
		form = RoomForm(request.POST, instance=room)
		if form.is_valid():
			form.save()
			messages.success(request, 'Room updated')
			return redirect('rooms_list')
	else:
		form = RoomForm(instance=room)
	return render(request, 'roomkeyutilization/room_form.html', {'form': form, 'room': room})


@login_required
def room_detail(request, pk):
	room = rk_models.Room.objects.get(pk=pk)
	schedules = room.schedules.select_related('instructor').order_by('start_time')
	history = room.history.select_related('instructor', 'created_by').all()[:20]
	transactions = rk_models.TransactionLog.objects.filter(room=room).select_related('key', 'instructor', 'borrowed_by').order_by('-borrowed_at')[:10]
	current_schedule = room.current_schedule()
	
	context = {
		'room': room,
		'schedules': schedules,
		'history': history,
		'transactions': transactions,
		'current_schedule': current_schedule,
	}
	return render(request, 'roomkeyutilization/room_detail.html', context)


@login_required
@user_passes_test(is_administrator)
def room_delete(request, pk):
	room = rk_models.Room.objects.get(pk=pk)
	if request.method == 'POST':
		room.delete()
		messages.success(request, f'Room {room.room_no} deleted')
		return redirect('rooms_list')
	return render(request, 'roomkeyutilization/room_confirm_delete.html', {'room': room})

def key_delete(request, pk):
	key = rk_models.Key.objects.get(pk=pk)
	transaction_count = key.transactions.count()
	
	if request.method == 'POST':
		key_code = key.code
		try:
			key.delete()
			messages.success(request, f'Key {key_code} deleted successfully!')
			return redirect('keys_list')
		except models.ProtectedError:
			# If key has transaction history, mark as maintenance instead of deleting
			key.status = rk_models.Key.STATUS_MAINTENANCE
			key.save()
			messages.warning(request, f'Key {key_code} cannot be deleted due to transaction history. Status changed to Maintenance instead.')
			return redirect('keys_list')
	
	context = {
		'key': key,
		'transaction_count': transaction_count,
		'has_transactions': transaction_count > 0
	}
	return render(request, 'roomkeyutilization/key_confirm_delete.html', context)

@login_required
@user_passes_test(is_administrator)
def schedules_list(request):
	"""List all schedules with filtering options"""
	schedules = rk_models.Schedule.objects.select_related('instructor', 'room').all()
	
	# Filter by room if specified
	room_filter = request.GET.get('room')
	if room_filter and room_filter != '':
		schedules = schedules.filter(room_id=room_filter)
	
	# Filter by instructor if specified
	instructor_filter = request.GET.get('instructor')
	if instructor_filter and instructor_filter != '':
		schedules = schedules.filter(instructor_id=instructor_filter)
	
	# Filter by day if specified
	day_filter = request.GET.get('day')
	if day_filter and day_filter != '':
		schedules = schedules.filter(days__icontains=day_filter)
	
	schedules = schedules.order_by('room__room_no', 'start_time')
	
	context = {
		'schedules': schedules,
		'rooms': rk_models.Room.objects.all().order_by('room_no'),
		'instructors': rk_models.Instructor.objects.all().order_by('name'),
		'selected_room': room_filter,
		'selected_instructor': instructor_filter,
		'selected_day': day_filter,
	}
	return render(request, 'roomkeyutilization/schedules_list.html', context)

@login_required
@user_passes_test(is_administrator)
def schedule_create(request):
	"""Create a new schedule"""
	if request.method == 'POST':
		form = ScheduleForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, 'Schedule created successfully!')
			return redirect('schedules_list')
	else:
		form = ScheduleForm()
	
	return render(request, 'roomkeyutilization/schedule_form.html', {
		'form': form,
		'title': 'Add Schedule',
		'button_text': 'Create Schedule'
	})

@login_required
@user_passes_test(is_administrator)
def schedule_edit(request, pk):
	"""Edit an existing schedule"""
	schedule = get_object_or_404(rk_models.Schedule, pk=pk)
	
	if request.method == 'POST':
		form = ScheduleForm(request.POST, instance=schedule)
		if form.is_valid():
			form.save()
			messages.success(request, 'Schedule updated successfully!')
			return redirect('schedules_list')
	else:
		form = ScheduleForm(instance=schedule)
	
	return render(request, 'roomkeyutilization/schedule_form.html', {
		'form': form,
		'schedule': schedule,
		'title': 'Edit Schedule',
		'button_text': 'Update Schedule'
	})

@login_required
@user_passes_test(is_administrator)
def schedule_delete(request, pk):
	"""Delete a schedule"""
	schedule = get_object_or_404(rk_models.Schedule, pk=pk)
	
	if request.method == 'POST':
		schedule.delete()
		messages.success(request, 'Schedule deleted successfully!')
		return redirect('schedules_list')
	
	return render(request, 'roomkeyutilization/schedule_confirm_delete.html', {'schedule': schedule})


@login_required
@user_passes_test(is_administrator)
def keys_list(request):
	keys = rk_models.Key.objects.select_related('room').all().order_by('code')
	return render(request, 'roomkeyutilization/keys_list.html', {'keys': keys})


@login_required
@user_passes_test(is_administrator)
def key_create(request):
	if request.method == 'POST':
		form = KeyForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, 'Key created')
			return redirect('keys_list')
	else:
		form = KeyForm()
	return render(request, 'roomkeyutilization/key_form.html', {'form': form})


@login_required
@user_passes_test(is_administrator)
def key_edit(request, pk):
	key = rk_models.Key.objects.get(pk=pk)
	if request.method == 'POST':
		form = KeyForm(request.POST, instance=key)
		if form.is_valid():
			form.save()
			messages.success(request, 'Key updated')
			return redirect('keys_list')
	else:
		form = KeyForm(instance=key)
	return render(request, 'roomkeyutilization/key_form.html', {'form': form, 'key': key})


@login_required
@user_passes_test(is_administrator)
def instructors_list(request):
	instructors = rk_models.Instructor.objects.all().order_by('name')
	return render(request, 'roomkeyutilization/instructors_list.html', {'instructors': instructors})


@login_required
@user_passes_test(is_administrator)
def instructor_create(request):
	if request.method == 'POST':
		form = InstructorForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, 'Instructor created')
			return redirect('instructors_list')
	else:
		form = InstructorForm()
	return render(request, 'roomkeyutilization/instructor_form.html', {'form': form})


@login_required
@user_passes_test(is_administrator)
def instructor_edit(request, pk):
	instructor = rk_models.Instructor.objects.get(pk=pk)
	if request.method == 'POST':
		form = InstructorForm(request.POST, instance=instructor)
		if form.is_valid():
			form.save()
			messages.success(request, 'Instructor updated')
			return redirect('instructors_list')
	else:
		form = InstructorForm(instance=instructor)
	return render(request, 'roomkeyutilization/instructor_form.html', {'form': form, 'instructor': instructor})


@login_required
@user_passes_test(is_administrator)
def instructor_delete(request, pk):
	instructor = rk_models.Instructor.objects.get(pk=pk)
	if request.method == 'POST':
		instructor.delete()
		messages.success(request, f'Instructor {instructor.name} deleted')
		return redirect('instructors_list')
	return render(request, 'roomkeyutilization/instructor_confirm_delete.html', {'instructor': instructor})


@login_required
@user_passes_test(is_administrator)
@login_required
@user_passes_test(is_administrator)
def schedule_create(request):
	if request.method == 'POST':
		form = ScheduleForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, 'Schedule created')
			return redirect('schedules_list')
	else:
		form = ScheduleForm()
	return render(request, 'roomkeyutilization/schedule_form.html', {'form': form})


@login_required
def borrow_key(request):
	if request.method == 'POST':
		form = BorrowForm(request.POST)
		if form.is_valid():
			key = form.cleaned_data.get('key')
			room = form.cleaned_data.get('room')
			instructor = form.cleaned_data.get('instructor')
			borrower_name = form.cleaned_data.get('borrower_name')
			# If key not chosen but room is, try to pick key assigned to room
			if not key and room:
				key = rk_models.Key.objects.filter(room=room, status=rk_models.Key.STATUS_AVAILABLE).first()
			if not key:
				messages.error(request, 'No available key selected or found for the chosen room.')
				return redirect('borrow_key')
			tx = rk_models.TransactionLog.objects.create(
				key=key, room=room, instructor=instructor, borrower_name=borrower_name, borrowed_by=request.user
			)
			key.status = rk_models.Key.STATUS_BORROWED
			key.save()
			messages.success(request, f'Key {key.code} borrowed by {borrower_name} successfully')
			return redirect('dashboard')
	else:
		form = BorrowForm()
	return render(request, 'roomkeyutilization/borrow_form.html', {'form': form})


@login_required
def return_key(request):
	if request.method == 'POST':
		form = ReturnForm(request.POST)
		if form.is_valid():
			tx = form.cleaned_data['transaction']
			tx.mark_returned(handler=request.user)
			messages.success(request, f'Key {tx.key.code} returned successfully')
			return redirect('dashboard')
	else:
		form = ReturnForm()
	return render(request, 'roomkeyutilization/return_form.html', {'form': form})


@login_required
@user_passes_test(is_administrator)
def transactions_list(request):
	# Get date filters from request
	start_date = request.GET.get('start_date')
	end_date = request.GET.get('end_date')
	
	# Base queryset
	txs = rk_models.TransactionLog.objects.select_related('key', 'room', 'instructor').all()
	
	# Apply date filters if provided (using timezone-aware comparison)
	philippines_tz = pytz.timezone('Asia/Manila')
	if start_date and end_date:
		# Both dates provided - use date range
		start_dt = datetime.strptime(start_date, '%Y-%m-%d')
		start_dt = philippines_tz.localize(start_dt.replace(hour=0, minute=0, second=0, microsecond=0))
		end_dt = datetime.strptime(end_date, '%Y-%m-%d')
		end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
		txs = txs.filter(borrowed_at__gte=start_dt, borrowed_at__lte=end_dt)
	elif start_date:
		# Only start date provided - show just that single day
		start_dt = datetime.strptime(start_date, '%Y-%m-%d')
		start_dt = philippines_tz.localize(start_dt.replace(hour=0, minute=0, second=0, microsecond=0))
		# Create end_dt from the same naive datetime, not the already-localized start_dt
		end_dt = datetime.strptime(start_date, '%Y-%m-%d')
		end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
		txs = txs.filter(borrowed_at__gte=start_dt, borrowed_at__lte=end_dt)
	elif end_date:
		# Only end date provided - show transactions up to that date
		end_dt = datetime.strptime(end_date, '%Y-%m-%d')
		end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
		txs = txs.filter(borrowed_at__lte=end_dt)
	
	txs = txs.order_by('-borrowed_at')
	
	context = {
		'transactions': txs,
		'start_date': start_date,
		'end_date': end_date,
	}
	return render(request, 'roomkeyutilization/transactions_list.html', context)


@login_required
@user_passes_test(is_administrator)
def mark_overdue(request):
	"""Mark transactions as overdue where borrowed_at is older than a threshold (e.g., 7 days)."""
	threshold = timezone.now() - timedelta(days=7)
	updated = rk_models.TransactionLog.objects.filter(status=rk_models.TransactionLog.STATUS_BORROWED, borrowed_at__lt=threshold).update(status=rk_models.TransactionLog.STATUS_OVERDUE)
	# Update related keys to overdue
	for tx in rk_models.TransactionLog.objects.filter(status=rk_models.TransactionLog.STATUS_OVERDUE):
		k = tx.key
		if k.status != rk_models.Key.STATUS_OVERDUE:
			k.status = rk_models.Key.STATUS_OVERDUE
			k.save()
	messages.success(request, f'Marked {updated} transactions as overdue')
	return redirect('transactions_list')


@login_required
@user_passes_test(is_administrator)
def sync_room_status(request):
	"""Manually synchronize all room statuses based on current key activities"""
	if request.method == 'POST':
		updated_count = 0
		room_updates = []
		
		for room in rk_models.Room.objects.all():
			old_status = room.status
			room.update_status_from_keys()
			if old_status != room.status:
				room_updates.append({
					'room': room.room_no,
					'old_status': old_status,
					'new_status': room.status
				})
				updated_count += 1
		
		if updated_count > 0:
			messages.success(request, f'Successfully synchronized {updated_count} room(s) status')
			for update in room_updates:
				messages.info(request, f"Room {update['room']}: {update['old_status']} → {update['new_status']}")
		else:
			messages.info(request, 'All room statuses are already synchronized')
		
		return redirect('rooms_list')
	
	# Show preview of what would be changed
	room_preview = []
	for room in rk_models.Room.objects.all():
		room_keys = room.keys.all()
		if not room_keys.exists():
			continue
		
		borrowed_keys = room_keys.filter(status=rk_models.Key.STATUS_BORROWED)
		maintenance_keys = room_keys.filter(status=rk_models.Key.STATUS_MAINTENANCE)
		
		predicted_status = room.status  # Default to current
		if borrowed_keys.exists():
			predicted_status = 'occupied'
		elif maintenance_keys.exists():
			predicted_status = 'maintenance'
		else:
			if room.status in ['occupied', 'maintenance']:
				predicted_status = 'available'
		
		if room.status != predicted_status:
			room_preview.append({
				'room': room,
				'current_status': room.status,
				'predicted_status': predicted_status,
				'borrowed_keys': borrowed_keys.count(),
				'maintenance_keys': maintenance_keys.count(),
				'total_keys': room_keys.count()
			})
	
	return render(request, 'roomkeyutilization/sync_room_status.html', {
		'room_preview': room_preview
	})

@login_required
@user_passes_test(is_administrator)
def report_daily(request):
	# Get date filters from request, default to today
	start_date = request.GET.get('start_date')
	end_date = request.GET.get('end_date')
	
	philippines_tz = pytz.timezone('Asia/Manila')
	
	if not start_date and not end_date:
		# Default to today's transactions in Philippines timezone
		now_phil = timezone.now().astimezone(philippines_tz)
		# Create naive datetime first, then localize
		today_naive = now_phil.replace(tzinfo=None)
		today_start = philippines_tz.localize(today_naive.replace(hour=0, minute=0, second=0, microsecond=0))
		today_end = philippines_tz.localize(today_naive.replace(hour=23, minute=59, second=59, microsecond=999999))
		txs = rk_models.TransactionLog.objects.filter(borrowed_at__gte=today_start, borrowed_at__lte=today_end).order_by('-borrowed_at')
		title = f'Daily Report - {now_phil.date()}'
	else:
		# Use provided date filters with timezone awareness
		txs = rk_models.TransactionLog.objects.all()
		if start_date and end_date:
			# Both dates provided - use date range
			start_dt = datetime.strptime(start_date, '%Y-%m-%d')
			start_dt = philippines_tz.localize(start_dt.replace(hour=0, minute=0, second=0, microsecond=0))
			end_dt = datetime.strptime(end_date, '%Y-%m-%d')
			end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
			txs = txs.filter(borrowed_at__gte=start_dt, borrowed_at__lte=end_dt)
		elif start_date:
			# Only start date provided - show just that single day
			start_dt = datetime.strptime(start_date, '%Y-%m-%d')
			start_dt = philippines_tz.localize(start_dt.replace(hour=0, minute=0, second=0, microsecond=0))
			# Create end_dt from the same naive datetime, not the already-localized start_dt
			end_dt = datetime.strptime(start_date, '%Y-%m-%d')
			end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
			txs = txs.filter(borrowed_at__gte=start_dt, borrowed_at__lte=end_dt)
		elif end_date:
			# Only end date provided - show transactions up to that date
			end_dt = datetime.strptime(end_date, '%Y-%m-%d')
			end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
			txs = txs.filter(borrowed_at__lte=end_dt)
		txs = txs.order_by('-borrowed_at')
		
		# Create appropriate title
		if start_date and end_date:
			title = f'Daily Report - {start_date} to {end_date}'
		elif start_date:
			title = f'Daily Report - {start_date}'
		elif end_date:
			title = f'Daily Report - Up to {end_date}'
		else:
			title = 'Daily Report'
	
	context = {
		'transactions': txs,
		'title': title,
		'start_date': start_date,
		'end_date': end_date,
	}
	return render(request, 'roomkeyutilization/reports/daily.html', context)


@login_required
@user_passes_test(is_administrator)
def report_weekly(request):
	# Get date filters from request, default to last 7 days
	start_date = request.GET.get('start_date')
	end_date = request.GET.get('end_date')
	
	philippines_tz = pytz.timezone('Asia/Manila')
	
	if not start_date and not end_date:
		# Default to last 7 days in Philippines timezone
		now_phil = timezone.now().astimezone(philippines_tz)
		week_ago_phil = now_phil - timedelta(days=7)
		# Create naive datetimes first, then localize
		week_start_naive = week_ago_phil.replace(tzinfo=None)
		now_end_naive = now_phil.replace(tzinfo=None)
		week_start = philippines_tz.localize(week_start_naive.replace(hour=0, minute=0, second=0, microsecond=0))
		now_end = philippines_tz.localize(now_end_naive.replace(hour=23, minute=59, second=59, microsecond=999999))
		txs = rk_models.TransactionLog.objects.filter(borrowed_at__gte=week_start, borrowed_at__lte=now_end).order_by('-borrowed_at')
		title = f'Weekly Report - {week_ago_phil.date()} to {now_phil.date()}'
	else:
		# Use provided date filters with timezone awareness
		txs = rk_models.TransactionLog.objects.all()
		if start_date and end_date:
			# Both dates provided - use date range
			start_dt = datetime.strptime(start_date, '%Y-%m-%d')
			start_dt = philippines_tz.localize(start_dt.replace(hour=0, minute=0, second=0, microsecond=0))
			end_dt = datetime.strptime(end_date, '%Y-%m-%d')
			end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
			txs = txs.filter(borrowed_at__gte=start_dt, borrowed_at__lte=end_dt)
		elif start_date:
			# Only start date provided - show just that single day
			start_dt = datetime.strptime(start_date, '%Y-%m-%d')
			start_dt = philippines_tz.localize(start_dt.replace(hour=0, minute=0, second=0, microsecond=0))
			# Create end_dt from the same naive datetime, not the already-localized start_dt
			end_dt = datetime.strptime(start_date, '%Y-%m-%d')
			end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
			txs = txs.filter(borrowed_at__gte=start_dt, borrowed_at__lte=end_dt)
		elif end_date:
			# Only end date provided - show transactions up to that date
			end_dt = datetime.strptime(end_date, '%Y-%m-%d')
			end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
			txs = txs.filter(borrowed_at__lte=end_dt)
		txs = txs.order_by('-borrowed_at')
		
		# Create appropriate title
		if start_date and end_date:
			title = f'Weekly Report - {start_date} to {end_date}'
		elif start_date:
			title = f'Weekly Report - {start_date}'
		elif end_date:
			title = f'Weekly Report - Up to {end_date}'
		else:
			title = 'Weekly Report'
	
	context = {
		'transactions': txs,
		'title': title,
		'start_date': start_date,
		'end_date': end_date,
	}
	return render(request, 'roomkeyutilization/reports/weekly.html', context)


@login_required
@user_passes_test(is_administrator)
def report_instructor(request, instructor_id):
	instr = rk_models.Instructor.objects.get(pk=instructor_id)
	txs = rk_models.TransactionLog.objects.filter(instructor=instr).order_by('-borrowed_at')
	return render(request, 'roomkeyutilization/reports/instructor.html', {'transactions': txs, 'instructor': instr})


@login_required
@user_passes_test(is_administrator)
def report_room_util(request):
	# Simple aggregation: count transactions per room
	data = rk_models.TransactionLog.objects.values('room__room_no').annotate(count=Count('id')).order_by('-count')
	return render(request, 'roomkeyutilization/reports/room_util.html', {'data': data})


@login_required
@user_passes_test(is_administrator)
def report_overdue(request):
	txs = rk_models.TransactionLog.objects.filter(status=rk_models.TransactionLog.STATUS_OVERDUE).order_by('-borrowed_at')
	return render(request, 'roomkeyutilization/reports/overdue.html', {'transactions': txs})


@user_passes_test(is_administrator)
def create_user(request):
	"""Administrators can create users with password and optional group assignment."""
	if request.method == 'POST':
		form = CreateUserForm(request.POST)
		if form.is_valid():
			User = get_user_model()
			username = form.cleaned_data['username']
			password = form.cleaned_data['password1']
			group_name = form.cleaned_data.get('group')

			user = User.objects.create_user(username=username, password=password)
			full_name = form.cleaned_data.get('full_name')
			if full_name:
				# Try to split into first/last; if not possible, store in first_name
				parts = full_name.split()
				user.first_name = parts[0]
				user.last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''
			user.is_staff = True
			user.save()

			if group_name:
				grp, _ = Group.objects.get_or_create(name=group_name)
				user.groups.add(grp)

			messages.success(request, f"User '{username}' created successfully")
			return redirect('create_user')
		else:
			messages.error(request, 'Please correct the errors below.')
	else:
		form = CreateUserForm()
	return render(request, 'roomkeyutilization/create_user.html', {'form': form})


class CustomLoginView(AuthLoginView):
	"""Custom LoginView that emits Django messages on success/failure so SweetAlert can display them."""
	template_name = 'roomkeyutilization/login.html'

	def get_form(self, form_class=None):
		form = super().get_form(form_class)
		# Add Bootstrap classes to default auth form fields
		try:
			form.fields['username'].widget.attrs.update({'class': 'form-control'})
			form.fields['password'].widget.attrs.update({'class': 'form-control'})
		except Exception:
			pass
		return form

	def form_valid(self, form):
		# Add a success message which will be shown after redirect by base.html
		messages.success(self.request, 'LOGIN success')
		return super().form_valid(form)

	def form_invalid(self, form):
		# Add an error message so SweetAlert shows invalid credentials
		# Prefer a generic message to avoid leaking info
		messages.error(self.request, 'Invalid username or password')
		return super().form_invalid(form)


class CustomLogoutView(AuthLogoutView):
	"""Custom LogoutView that adds a message so SweetAlert can show it on the login page."""
	# redirect to login page after logout
	next_page = reverse_lazy('login')
	# ensure GET is accepted
	http_method_names = ['get', 'post', 'head', 'options']

	def dispatch(self, request, *args, **kwargs):
		messages.info(request, 'Logged out successfully')
		return super().dispatch(request, *args, **kwargs)

	def get(self, request, *args, **kwargs):
		"""Allow GET to perform logout (keeps existing link behavior).

		Perform an explicit logout and redirect to the login page. This is
		more reliable than delegating to the parent when link-based logout is used.
		"""
		auth_logout(request)
		messages.info(request, 'Logged out successfully')
		return redirect(reverse_lazy('login'))


@login_required
@user_passes_test(is_administrator)
def export_transactions_pdf(request):
	"""Export transactions as PDF report using ReportLab"""
	try:
		from reportlab.lib.pagesizes import A4, letter
		from reportlab.lib import colors
		from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
		from reportlab.lib.units import inch, mm
		from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
		from reportlab.platypus.tableofcontents import TableOfContents
		from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
		from reportlab.lib.utils import ImageReader
		from io import BytesIO
		import os
		from django.conf import settings
	except ImportError:
		messages.error(request, 'PDF export requires reportlab. Please install: pip install reportlab')
		return redirect('transactions_list')
	
	# Get context data for the report
	context = _get_report_context(request)
	
	# Create PDF response
	response = HttpResponse(content_type='application/pdf')
	filename = f'transactions_report_{context["report_id"]}.pdf'
	response['Content-Disposition'] = f'attachment; filename="{filename}"'
	
	# Create PDF document
	buffer = BytesIO()
	doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=0.5*inch, leftMargin=0.5*inch, 
							topMargin=0.75*inch, bottomMargin=0.75*inch)
	
	# Get styles with lilac theme
	styles = getSampleStyleSheet()
	title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=18, 
								 textColor=colors.HexColor('#8B4F9F'), alignment=TA_CENTER, 
								 fontName='Helvetica-Bold')
	heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading2'], fontSize=14, 
								   textColor=colors.HexColor('#8B4F9F'), fontName='Helvetica-Bold')
	normal_style = styles['Normal']
	
	# Build PDF content
	story = []
	
	# Header with logos
	try:
		# Logo paths
		isu_logo_path = os.path.join(settings.BASE_DIR, 'roomkeyutilization', 'static', 'img', 'isu.png')
		ccsict_logo_path = os.path.join(settings.BASE_DIR, 'roomkeyutilization', 'static', 'img', 'ccsict.png')
		
		# Header table with logos and text
		header_data = []
		header_row = []
		
		# Left logo
		if os.path.exists(isu_logo_path):
			isu_logo = Image(isu_logo_path, width=60, height=60)
			header_row.append(isu_logo)
		else:
			header_row.append('')
		
		# Center text matching the Isabela State University format
		center_text = '''<para align=center>Republic of the Philippines<br/>
							 <b>ISABELA STATE UNIVERSITY</b><br/>
							 Cauayan Campus<br/>
							 San Fermin, Cauayan City, Isabela</para>'''
		header_row.append(Paragraph(center_text, ParagraphStyle('HeaderCenter', 
																	 parent=normal_style, fontSize=11, 
																	 alignment=TA_CENTER, fontName='Helvetica')))
		
		# Right logo
		if os.path.exists(ccsict_logo_path):
			ccsict_logo = Image(ccsict_logo_path, width=60, height=60)
			header_row.append(ccsict_logo)
		else:
			header_row.append('')
		
		header_data.append(header_row)
		
		header_table = Table(header_data, colWidths=[1*inch, 5*inch, 1*inch])
		header_table.setStyle(TableStyle([
			('ALIGN', (0, 0), (0, 0), 'CENTER'),  # Left logo center
			('ALIGN', (1, 0), (1, 0), 'CENTER'),  # Center text
			('ALIGN', (2, 0), (2, 0), 'CENTER'),  # Right logo center
			('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
			('LEFTPADDING', (0, 0), (-1, -1), 0),
			('RIGHTPADDING', (0, 0), (-1, -1), 0),
		]))
		story.append(header_table)
		
		# Department line without border (simple text)
		dept_style = ParagraphStyle('Department', parent=normal_style, fontSize=12, 
										 alignment=TA_CENTER, fontName='Helvetica-Bold',
										 textColor=colors.HexColor('#8B4F9F'))  # Lilac color
		story.append(Paragraph("COLLEGE OF COMPUTING STUDIES, INFORMATION AND COMMUNICATIONS TECHNOLOGY", dept_style))
		story.append(Spacer(1, 0.3*inch))
		
	except Exception as e:
		# Fallback to text-only header if logos fail
		story.append(Paragraph("Republic of the Philippines", normal_style))
		story.append(Paragraph("ISABELA STATE UNIVERSITY", title_style))
		story.append(Paragraph("Cauayan Campus", normal_style))
		story.append(Paragraph("San Fermin, Cauayan City, Isabela", normal_style))
		story.append(Paragraph("COLLEGE OF COMPUTING STUDIES, INFORMATION AND COMMUNICATIONS TECHNOLOGY", 
								 ParagraphStyle('DeptFallback', parent=normal_style, fontSize=12, 
												 alignment=TA_CENTER, fontName='Helvetica-Bold')))
		story.append(Spacer(1, 0.2*inch))
	
	# Report title
	story.append(Paragraph("ROOM KEY UTILIZATION REPORT", title_style))
	story.append(Paragraph("Transaction Log and Usage Analytics", 
						 ParagraphStyle('Subtitle', parent=normal_style, fontSize=10, 
										 alignment=TA_CENTER, textColor=colors.HexColor('#666666'))))
	story.append(Spacer(1, 0.3*inch))
	
	# Report Information in a bordered box
	info_data = [
		['Report ID:', context['report_id'], 'Generated Date:', context['generated_date']],
		['Generated By:', context['generated_by'], 'Department:', 'CCSICT'],
	]
	if context.get('period_text'):
		info_data.append(['Report Period:', context['period_text'], 'Status:', 'Official Report'])
	
	info_table = Table(info_data, colWidths=[1.3*inch, 2.2*inch, 1.3*inch, 2.2*inch])
	info_table.setStyle(TableStyle([
		('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
		('FONTSIZE', (0, 0), (-1, -1), 9),
		('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#8B4F9F')),
		('TEXTCOLOR', (2, 0), (2, -1), colors.HexColor('#8B4F9F')),
		('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
		('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
		('VALIGN', (0, 0), (-1, -1), 'TOP'),
		('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#D8BFD8')),
		('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8F0FF')),
		('LEFTPADDING', (0, 0), (-1, -1), 8),
		('RIGHTPADDING', (0, 0), (-1, -1), 8),
		('TOPPADDING', (0, 0), (-1, -1), 6),
		('BOTTOMPADDING', (0, 0), (-1, -1), 6),
	]))
	story.append(info_table)
	story.append(Spacer(1, 0.25*inch))
	
	# Filter info removed per user request
	
	# Summary Statistics with enhanced styling
	story.append(Paragraph("TRANSACTION SUMMARY", heading_style))
	story.append(Spacer(1, 0.1*inch))
	
	summary_data = [
		['Total Transactions', 'Completed Returns', 'Currently Borrowed', 'Overdue Items'], 
		[str(context['total_count']), str(context['returned_count']), 
		 str(context['borrowed_count']), str(context['overdue_count'])]
	]
	summary_table = Table(summary_data, colWidths=[1.75*inch, 1.75*inch, 1.75*inch, 1.75*inch])
	summary_table.setStyle(TableStyle([
		('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8B4F9F')),
		('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
		('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8F0FF')),
		('ALIGN', (0, 0), (-1, -1), 'CENTER'),
		('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
		('FONTNAME', (0, 1), (-1, -1), 'Helvetica-Bold'),
		('FONTSIZE', (0, 0), (-1, 0), 10),
		('FONTSIZE', (0, 1), (-1, -1), 18),
		('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#8B4F9F')),
		('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#8B4F9F')),
		('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
		('TOPPADDING', (0, 0), (-1, -1), 12),
		('BOTTOMPADDING', (0, 0), (-1, -1), 12),
	]))
	story.append(summary_table)
	story.append(Spacer(1, 0.3*inch))
	
	# Create styles for table cells (used in both borrowed and completed sections)
	cell_style = ParagraphStyle('TableCell', parent=normal_style, fontSize=8, 
								alignment=TA_LEFT, fontName='Helvetica')
	center_cell_style = ParagraphStyle('TableCellCenter', parent=normal_style, fontSize=8, 
									   alignment=TA_CENTER, fontName='Helvetica')
	
	# Currently Borrowed Keys
	if context.get('borrowed_transactions'):
		story.append(Paragraph(f"CURRENTLY BORROWED KEYS ({len(context['borrowed_transactions'])})", heading_style))
		
		borrowed_data = [['Key Code', 'Room Details', 'Instructor', 'Borrowed By', 'Borrowed Date', 'Status']]
		for tx in context['borrowed_transactions']:
			# Format room details as paragraph
			if tx.room:
				room_text = f"{tx.room.room_no}<br/>{tx.room.get_building_display()}"
			else:
				room_text = 'N/A'
			
			# Format borrowed date as paragraph
			if hasattr(tx, 'borrowed_at_phil') and tx.borrowed_at_phil:
				date_text = f"{tx.borrowed_at_phil.strftime('%m/%d/%Y')}<br/>{tx.borrowed_at_phil.strftime('%I:%M %p')}"
			else:
				date_text = 'N/A'
			
			borrowed_data.append([
				Paragraph(tx.key.code if tx.key else 'N/A', center_cell_style),
				Paragraph(room_text, cell_style),
				Paragraph(tx.instructor.name if tx.instructor else 'N/A', cell_style),
				Paragraph(tx.borrower_name or 'N/A', cell_style),
				Paragraph(date_text, center_cell_style),
				Paragraph(tx.get_status_display(), center_cell_style)
			])
		
		borrowed_table = Table(borrowed_data, colWidths=[0.9*inch, 1.4*inch, 1.2*inch, 1.2*inch, 1.0*inch, 0.9*inch])
		borrowed_table.setStyle(TableStyle([
			('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8B4F9F')),
			('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
			('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
			('FONTSIZE', (0, 0), (-1, 0), 9),
			('ALIGN', (0, 0), (-1, 0), 'CENTER'),
			('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#8B4F9F')),
			('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
			('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8F0FF')]),
			('LEFTPADDING', (0, 0), (-1, -1), 4),
			('RIGHTPADDING', (0, 0), (-1, -1), 4),
			('TOPPADDING', (0, 0), (-1, -1), 6),
			('BOTTOMPADDING', (0, 0), (-1, -1), 6),
		]))
		story.append(borrowed_table)
		story.append(Spacer(1, 0.2*inch))
	
	# Completed Transactions
	if context.get('completed_transactions'):
		story.append(Paragraph(f"COMPLETED TRANSACTIONS ({len(context['completed_transactions'])})", heading_style))
		
		completed_data = [['Key Code', 'Room Details', 'Instructor', 'Borrowed By', 'Borrowed', 'Returned', 'Duration']]
		for tx in context['completed_transactions']:
			# Format room details as paragraph
			if tx.room:
				room_text = f"{tx.room.room_no}<br/>{tx.room.get_building_display()}"
			else:
				room_text = 'N/A'
			
			# Format dates as paragraphs using Philippines time
			if hasattr(tx, 'borrowed_at_phil') and tx.borrowed_at_phil:
				borrowed_text = f"{tx.borrowed_at_phil.strftime('%m/%d/%Y')}<br/>{tx.borrowed_at_phil.strftime('%I:%M %p')}"
			else:
				borrowed_text = 'N/A'
				
			if hasattr(tx, 'returned_at_phil') and tx.returned_at_phil:
				returned_text = f"{tx.returned_at_phil.strftime('%m/%d/%Y')}<br/>{tx.returned_at_phil.strftime('%I:%M %p')}"
			else:
				returned_text = '—'
			
			completed_data.append([
				Paragraph(tx.key.code if tx.key else 'N/A', center_cell_style),
				Paragraph(room_text, cell_style),
				Paragraph(tx.instructor.name if tx.instructor else 'N/A', cell_style),
				Paragraph(tx.borrower_name or 'N/A', cell_style),
				Paragraph(borrowed_text, center_cell_style),
				Paragraph(returned_text, center_cell_style),
				Paragraph(getattr(tx, 'duration_text', 'N/A'), center_cell_style)
			])
		
		completed_table = Table(completed_data, colWidths=[0.8*inch, 1.3*inch, 1.0*inch, 1.0*inch, 0.9*inch, 0.9*inch, 0.7*inch])
		completed_table.setStyle(TableStyle([
			('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8B4F9F')),
			('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
			('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
			('FONTSIZE', (0, 0), (-1, 0), 9),
			('ALIGN', (0, 0), (-1, 0), 'CENTER'),
			('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#8B4F9F')),
			('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
			('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8F0FF')]),
			('LEFTPADDING', (0, 0), (-1, -1), 4),
			('RIGHTPADDING', (0, 0), (-1, -1), 4),
			('TOPPADDING', (0, 0), (-1, -1), 6),
			('BOTTOMPADDING', (0, 0), (-1, -1), 6),
		])
		)
		story.append(completed_table)
		story.append(Spacer(1, 0.2*inch))
	
	# No data message
	if not context.get('borrowed_transactions') and not context.get('completed_transactions'):
		story.append(Paragraph("No transaction records found for the selected period.", normal_style))
		story.append(Spacer(1, 0.2*inch))
	
	# Signature Section with enhanced styling
	story.append(Spacer(1, 0.4*inch))
	story.append(Paragraph("DOCUMENT VERIFICATION AND APPROVAL", heading_style))
	story.append(Spacer(1, 0.2*inch))
	
	# Create signature blocks with proper spacing
	sig_data = [
		['Prepared By:', 'Reviewed By:', 'Approved By:'],
		['', '', ''],  # Space for signatures
		['', '', ''],  # More space
		['Name & Signature', 'OJT/Staff Signature', 'Administrator Signature']
	]
	sig_table = Table(sig_data, colWidths=[2.3*inch, 2.3*inch, 2.4*inch], rowHeights=[0.3*inch, 0.8*inch, 0.2*inch, 0.3*inch])
	sig_table.setStyle(TableStyle([
		('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
		('FONTNAME', (0, 3), (-1, 3), 'Helvetica'),
		('FONTSIZE', (0, 0), (-1, 0), 10),
		('FONTSIZE', (0, 3), (-1, 3), 8),
		('ALIGN', (0, 0), (-1, -1), 'CENTER'),
		('VALIGN', (0, 0), (-1, -1), 'TOP'),
		('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#003366')),
		('TEXTCOLOR', (0, 3), (-1, 3), colors.HexColor('#666666')),
		# Add signature lines
		('LINEBELOW', (0, 1), (-1, 1), 1, colors.HexColor('#003366')),
		('LEFTPADDING', (0, 0), (-1, -1), 10),
		('RIGHTPADDING', (0, 0), (-1, -1), 10),
	]))
	story.append(sig_table)
	
	# Footer
	story.append(Spacer(1, 0.3*inch))
	story.append(Paragraph("Room Key Utilization System | College of Computer Studies and Information Communication Technology", 
						   ParagraphStyle('Footer', parent=normal_style, fontSize=8, alignment=TA_CENTER)))
	story.append(Paragraph(f"Generated on {context['generated_date']} | Confidential Document", 
						   ParagraphStyle('Footer', parent=normal_style, fontSize=8, alignment=TA_CENTER)))
	
	# Build PDF
	try:
		doc.build(story)
		pdf = buffer.getvalue()
		buffer.close()
		response.write(pdf)
		return response
	except Exception as e:
		messages.error(request, f'PDF generation failed: {str(e)}')
		return redirect('transactions_list')


@login_required
@user_passes_test(is_administrator)
def export_transactions_word(request):
	"""Export transactions as Word document using professional template"""
	try:
		from docx import Document
		from docx.shared import Inches, RGBColor
		from docx.enum.text import WD_ALIGN_PARAGRAPH
		from docx.oxml.shared import OxmlElement, qn
	except ImportError:
		messages.error(request, 'Word export requires python-docx. Please install: pip install python-docx')
		return redirect('transactions_list')
	
	# Get context data for the report
	context = _get_report_context(request)
	
	# Create Word document with professional styling
	doc = Document()
	
	# Header Section
	header = doc.sections[0].header
	header_p = header.paragraphs[0]
	header_p.text = "University Key Management - Room Key Utilization System"
	header_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
	
	# Title
	title = doc.add_heading('Room Key Utilization Transaction Report', 0)
	title.alignment = WD_ALIGN_PARAGRAPH.CENTER
	
	# Report metadata
	meta_p = doc.add_paragraph()
	meta_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
	meta_run = meta_p.add_run(f"Generated: {context['generated_date']}")
	if context['period_text']:
		meta_run = meta_p.add_run(f" | Period: {context['period_text']}")
	meta_run = meta_p.add_run(f" | Report ID: {context['report_id']}")
	
	doc.add_paragraph()  # Empty line
	
	# Summary Section
	summary_p = doc.add_paragraph()
	summary_p.add_run('Report Summary: ').bold = True
	summary_p.add_run(f"Total: {context['total_count']} | ")
	summary_p.add_run(f"Returned: {context['returned_count']} | ")
	summary_p.add_run(f"Borrowed: {context['borrowed_count']} | ")
	summary_p.add_run(f"Overdue: {context['overdue_count']}")
	
	doc.add_paragraph()  # Empty line
	
	# Currently Borrowed Section
	if context['borrowed_transactions']:
		doc.add_heading('⚠️ Currently Borrowed Keys', level=1)
		table = doc.add_table(rows=1, cols=9)
		table.style = 'Table Grid'
		
		# Header row
		hdr_cells = table.rows[0].cells
		headers = ['Key Code', 'Room/Location', 'Type', 'Instructor', 'Borrowed By', 'Borrowed At', 'Elapsed', 'Status', 'Remarks']
		for i, header in enumerate(headers):
			hdr_cells[i].text = header
			hdr_cells[i].paragraphs[0].runs[0].bold = True
		
		# Data rows
		for tx in context['borrowed_transactions']:
			row_cells = table.add_row().cells
			row_cells[0].text = tx.key.code if tx.key else 'N/A'
			row_cells[1].text = f"{tx.room.room_no} - {tx.room.building}" if tx.room else 'N/A'
			row_cells[2].text = tx.room.get_room_type_display() if tx.room else 'N/A'
			row_cells[3].text = tx.instructor.name if tx.instructor else 'N/A'
			row_cells[4].text = tx.borrower_name if tx.borrower_name else 'N/A'
			row_cells[5].text = tx.borrowed_at.strftime('%m/%d/%Y %I:%M %p') if tx.borrowed_at else 'N/A'
			row_cells[6].text = tx.duration_text if hasattr(tx, 'duration_text') else 'N/A'
			row_cells[7].text = tx.get_status_display()
			row_cells[8].text = tx.remarks if hasattr(tx, 'remarks') else ''
		
		doc.add_paragraph()  # Empty line
	
	# Completed Transactions Section
	if context['completed_transactions']:
		doc.add_heading('✓ Completed Transactions', level=1)
		table = doc.add_table(rows=1, cols=10)
		table.style = 'Table Grid'
		
		# Header row
		hdr_cells = table.rows[0].cells
		headers = ['Key Code', 'Room/Location', 'Type', 'Instructor', 'Borrowed By', 'Borrowed At', 'Returned At', 'Duration', 'Status', 'Remarks']
		for i, header in enumerate(headers):
			hdr_cells[i].text = header
			hdr_cells[i].paragraphs[0].runs[0].bold = True
		
		# Data rows
		for tx in context['completed_transactions']:
			row_cells = table.add_row().cells
			row_cells[0].text = tx.key.code if tx.key else 'N/A'
			row_cells[1].text = f"{tx.room.room_no} - {tx.room.building}" if tx.room else 'N/A'
			row_cells[2].text = tx.room.get_room_type_display() if tx.room else 'N/A'
			row_cells[3].text = tx.instructor.name if tx.instructor else 'N/A'
			row_cells[4].text = tx.borrower_name if tx.borrower_name else 'N/A'
			row_cells[5].text = tx.borrowed_at.strftime('%m/%d/%Y %I:%M %p') if tx.borrowed_at else 'N/A'
			row_cells[6].text = tx.returned_at.strftime('%m/%d/%Y %I:%M %p') if tx.returned_at else '—'
			row_cells[7].text = tx.duration_text if hasattr(tx, 'duration_text') else 'N/A'
			row_cells[8].text = tx.get_status_display()
			row_cells[9].text = tx.remarks if hasattr(tx, 'remarks') else ''
	
	# Signature Section
	doc.add_page_break()
	doc.add_heading('Report Verification & Approval', level=1)
	
	sig_table = doc.add_table(rows=4, cols=3)
	sig_table.style = 'Table Grid'
	
	# Headers
	sig_table.cell(0, 0).text = 'Prepared By:'
	sig_table.cell(0, 1).text = 'Verified By (OJT/Staff):'
	sig_table.cell(0, 2).text = 'Approved By (Administrator):'
	
	# Signature lines
	for i in range(3):
		sig_table.cell(1, i).text = '\n\n_________________________'
		sig_table.cell(2, i).text = 'Name & Position:'
		sig_table.cell(3, i).text = 'Date: _______________'
	
	# Footer
	footer = doc.sections[0].footer
	footer_p = footer.paragraphs[0]
	footer_p.text = f"Room Key Utilization System v1.0 | Report ID: {context['report_id']} | Confidential - For Internal Use Only"
	footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
	
	# Save to response
	response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
	filename = f'transactions_report_{context["report_id"]}.docx'
	response['Content-Disposition'] = f'attachment; filename="{filename}"'
	
	doc.save(response)
	return response


def _get_report_context(request):
	"""Helper function to prepare context data for reports"""
	from datetime import timedelta
	
	# Get Philippines timezone
	philippines_tz = pytz.timezone('Asia/Manila')
	
	# Get date filters
	start_date = request.GET.get('start_date')
	end_date = request.GET.get('end_date')
	
	# Get filtered transactions using timezone-aware filtering
	txs = rk_models.TransactionLog.objects.select_related('key', 'room', 'instructor').all()
	
	# Apply date filters with timezone awareness (same logic as other views)
	if start_date and end_date:
		# Both dates provided - use date range
		start_dt = datetime.strptime(start_date, '%Y-%m-%d')
		start_dt = philippines_tz.localize(start_dt.replace(hour=0, minute=0, second=0, microsecond=0))
		end_dt = datetime.strptime(end_date, '%Y-%m-%d')
		end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
		txs = txs.filter(borrowed_at__gte=start_dt, borrowed_at__lte=end_dt)
	elif start_date:
		# Only start date provided - show just that single day
		start_dt = datetime.strptime(start_date, '%Y-%m-%d')
		start_dt = philippines_tz.localize(start_dt.replace(hour=0, minute=0, second=0, microsecond=0))
		# Create end_dt from the same naive datetime, not the already-localized start_dt
		end_dt = datetime.strptime(start_date, '%Y-%m-%d')
		end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
		txs = txs.filter(borrowed_at__gte=start_dt, borrowed_at__lte=end_dt)
	elif end_date:
		# Only end date provided - show transactions up to that date
		end_dt = datetime.strptime(end_date, '%Y-%m-%d')
		end_dt = philippines_tz.localize(end_dt.replace(hour=23, minute=59, second=59, microsecond=999999))
		txs = txs.filter(borrowed_at__lte=end_dt)
	
	txs = txs.order_by('-borrowed_at')
	
	# Process transactions with additional data
	borrowed_transactions = []
	completed_transactions = []
	
	for tx in txs:
		# Add Philippines timezone conversion
		if tx.borrowed_at:
			tx.borrowed_at_phil = tx.borrowed_at.astimezone(philippines_tz)
		if tx.returned_at:
			tx.returned_at_phil = tx.returned_at.astimezone(philippines_tz)
			
		# Calculate duration and add extra fields
		if tx.borrowed_at:
			if tx.returned_at:
				duration = tx.returned_at - tx.borrowed_at
				tx.duration_text = _format_duration(duration)
				tx.status_class = 'returned'
				tx.remarks_class = 'good'
				tx.remarks = 'On time' if duration.total_seconds() < 3600 else 'Extended use'
				completed_transactions.append(tx)
			else:
				duration = timezone.now() - tx.borrowed_at
				tx.duration_text = _format_duration(duration)
				if duration.total_seconds() > 86400:  # 24 hours
					tx.status_class = 'overdue'
					tx.remarks_class = ''
					tx.remarks = f'Key not returned - {int(duration.days * 24 + duration.seconds / 3600)}hrs'
				else:
					tx.status_class = 'borrowed'
					tx.remarks_class = ''
					tx.remarks = 'Outside scheduled time' if duration.total_seconds() > 14400 else ''  # 4 hours
				borrowed_transactions.append(tx)
	
	# Calculate statistics
	total_count = txs.count()
	returned_count = len(completed_transactions)
	borrowed_count = len(borrowed_transactions)
	overdue_count = len([tx for tx in borrowed_transactions if tx.status_class == 'overdue'])
	
	# Generate report metadata using Philippines time
	phil_now = timezone.now().astimezone(philippines_tz)
	report_id = f"RKU-{phil_now.strftime('%Y-%m%d-%H%M')}"
	generated_date = phil_now.strftime('%B %d, %Y at %I:%M %p')
	
	# Period text
	period_text = ""
	if start_date and end_date:
		period_text = f"{start_date} to {end_date}"
	elif start_date:
		period_text = f"From {start_date}"
	elif end_date:
		period_text = f"Until {end_date}"
	
	# Filter text
	filter_parts = []
	if start_date or end_date:
		if start_date and end_date:
			filter_parts.append(f"Date Range: {start_date} to {end_date}")
		elif start_date:
			filter_parts.append(f"From Date: {start_date}")
		elif end_date:
			filter_parts.append(f"Until Date: {end_date}")
	else:
		filter_parts.append("All Dates")
	
	filter_parts.extend(["All Departments", "All Users", "All Status", "All Room Types"])
	filter_text = " • ".join(filter_parts)
	
	return {
		'report_id': report_id,
		'generated_date': generated_date,
		'generated_by': f"{request.user.get_full_name() or request.user.username}",
		'period_text': period_text,
		'filter_text': filter_text,
		'total_count': total_count,
		'returned_count': returned_count,
		'borrowed_count': borrowed_count,
		'overdue_count': overdue_count,
		'borrowed_transactions': borrowed_transactions,
		'completed_transactions': completed_transactions,
	}


def _format_duration(duration):
	"""Format duration in a human-readable way"""
	total_seconds = int(duration.total_seconds())
	days = total_seconds // 86400
	hours = (total_seconds % 86400) // 3600
	minutes = (total_seconds % 3600) // 60
	
	if days > 0:
		return f"{days}d {hours}h"
	elif hours > 0:
		return f"{hours}h {minutes}m"
	elif minutes > 0:
		return f"{minutes}m"
	else:
		return "< 1m"



