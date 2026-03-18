from django.core.management.base import BaseCommand
from roomkeyutilization.models import Room, RoomHistory


class Command(BaseCommand):
    help = 'Synchronize all room statuses based on current key activities'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be updated without making changes',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        updated_count = 0
        
        self.stdout.write(
            self.style.SUCCESS('Starting room status synchronization...')
        )
        
        for room in Room.objects.all():
            old_status = room.status
            
            if dry_run:
                # Simulate the update to see what would change
                room_keys = room.keys.all()
                if not room_keys.exists():
                    continue
                
                borrowed_keys = room_keys.filter(status='borrowed')
                maintenance_keys = room_keys.filter(status='maintenance')
                
                new_status = room.status  # Default to current status
                if borrowed_keys.exists():
                    new_status = 'occupied'
                elif maintenance_keys.exists():
                    new_status = 'maintenance'
                else:
                    if room.status in ['occupied', 'maintenance']:
                        new_status = 'available'
                
                if old_status != new_status:
                    self.stdout.write(
                        f'[DRY RUN] Room {room.room_no}: {old_status} -> {new_status}'
                    )
                    updated_count += 1
            else:
                # Actually update the room status
                room.update_status_from_keys()
                if old_status != room.status:
                    self.stdout.write(
                        f'Room {room.room_no}: {old_status} -> {room.status}'
                    )
                    updated_count += 1
        
        if dry_run:
            self.stdout.write(
                self.style.WARNING(f'[DRY RUN] Would update {updated_count} room(s)')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f'Successfully updated {updated_count} room(s)')
            )