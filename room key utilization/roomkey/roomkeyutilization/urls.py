from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Serve the login form at the root using `login.html` via our custom view
    path('', views.CustomLoginView.as_view(), name='home'),
    # Keep an explicit login path pointing to the same view
    path('login/', views.CustomLoginView.as_view(), name='login'),
    # Provide the Django-default accounts/login/ alias so redirects land on our login page
    path('accounts/login/', views.CustomLoginView.as_view()),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('users/create/', views.create_user, name='create_user'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    # Management views
    path('rooms/', views.rooms_list, name='rooms_list'),
    path('rooms/add/', views.room_create, name='room_create'),
    path('rooms/<int:pk>/edit/', views.room_edit, name='room_edit'),
    path('keys/', views.keys_list, name='keys_list'),
    path('keys/add/', views.key_create, name='key_create'),
    path('keys/<int:pk>/edit/', views.key_edit, name='key_edit'),
    path('keys/<int:pk>/delete/', views.key_delete, name='key_delete'),
    
    # Schedules
    path('schedules/', views.schedules_list, name='schedules_list'),
    path('schedules/add/', views.schedule_create, name='schedule_create'),
    path('schedules/<int:pk>/edit/', views.schedule_edit, name='schedule_edit'),
    path('schedules/<int:pk>/delete/', views.schedule_delete, name='schedule_delete'),
    path('instructors/', views.instructors_list, name='instructors_list'),
    path('instructors/add/', views.instructor_create, name='instructor_create'),
    path('instructors/<int:pk>/edit/', views.instructor_edit, name='instructor_edit'),
    path('instructors/<int:pk>/delete/', views.instructor_delete, name='instructor_delete'),
    path('rooms/<int:pk>/', views.room_detail, name='room_detail'),
    path('rooms/<int:pk>/delete/', views.room_delete, name='room_delete'),
    path('schedules/', views.schedules_list, name='schedules_list'),
    path('schedules/add/', views.schedule_create, name='schedule_create'),
    # Borrow/return
    path('borrow/', views.borrow_key, name='borrow_key'),
    path('return/', views.return_key, name='return_key'),
    path('transactions/', views.transactions_list, name='transactions_list'),
    path('transactions/export/pdf/', views.export_transactions_pdf, name='export_transactions_pdf'),
    path('transactions/export/word/', views.export_transactions_word, name='export_transactions_word'),
    # Reports
    path('reports/daily/', views.report_daily, name='report_daily'),
    path('reports/weekly/', views.report_weekly, name='report_weekly'),
    path('reports/instructor/<int:instructor_id>/', views.report_instructor, name='report_instructor'),
    path('reports/room-util/', views.report_room_util, name='report_room_util'),
    path('reports/overdue/', views.report_overdue, name='report_overdue'),
    # Admin actions
    path('admin/mark-overdue/', views.mark_overdue, name='mark_overdue'),
    path('admin/sync-room-status/', views.sync_room_status, name='sync_room_status'),
]
