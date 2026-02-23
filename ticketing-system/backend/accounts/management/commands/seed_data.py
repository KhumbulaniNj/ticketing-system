from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from tickets.models import Category, Ticket

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with demo users, categories, and tickets'

    def handle(self, *args, **options):
        # Create Admin
        admin, _ = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@example.com', 'role': User.Role.ADMIN, 'is_staff': True, 'is_superuser': True}
        )
        if not admin.check_password('admin123'):
            admin.set_password('admin123')
            admin.save()
        self.stdout.write('Admin: admin / admin123')

        # Create Support agents
        support1, _ = User.objects.get_or_create(
            username='support1',
            defaults={'email': 'support1@example.com', 'role': User.Role.SUPPORT, 'created_by': admin}
        )
        if not support1.check_password('support123'):
            support1.set_password('support123')
            support1.save()
        support2, _ = User.objects.get_or_create(
            username='support2',
            defaults={'email': 'support2@example.com', 'role': User.Role.SUPPORT, 'created_by': admin}
        )
        if not support2.check_password('support123'):
            support2.set_password('support123')
            support2.save()
        self.stdout.write('Support: support1 / support123, support2 / support123')

        # Create regular users
        for i in range(1, 6):
            u, _ = User.objects.get_or_create(
                username=f'user{i}',
                defaults={'email': f'user{i}@example.com', 'role': User.Role.USER}
            )
            if not u.check_password('user123'):
                u.set_password('user123')
                u.save()
        self.stdout.write('Users: user1..user5 / user123')

        # Categories
        cat_bug, _ = Category.objects.get_or_create(name='Bug', defaults={'description': 'Software bugs', 'created_by': admin})
        cat_feature, _ = Category.objects.get_or_create(name='Feature', defaults={'description': 'Feature requests', 'created_by': admin})
        cat_other, _ = Category.objects.get_or_create(name='Other', defaults={'created_by': admin})

        users = list(User.objects.filter(role=User.Role.USER)[:5])
        if not users:
            return
        # Sample tickets
        tickets_data = [
            ('Login issue', 'Cannot log in with correct password', 'High', Ticket.Status.OPEN, None),
            ('Slow performance', 'App is slow on dashboard', 'Medium', Ticket.Status.IN_PROGRESS, support1),
            ('Password reset', 'Reset email not received', 'Low', Ticket.Status.RESOLVED, support2),
            ('New export feature', 'Allow CSV export of tickets', 'Medium', Ticket.Status.OPEN, None),
            ('Mobile layout', 'Layout broken on mobile', 'High', Ticket.Status.IN_PROGRESS, support1),
        ]
        for title, desc, priority, status, assigned in tickets_data:
            Ticket.objects.get_or_create(
                title=title,
                created_by=users[0],
                defaults={
                    'description': desc,
                    'priority': priority,
                    'status': status,
                    'category': cat_bug if 'issue' in title.lower() or 'bug' in desc.lower() else cat_feature,
                    'assigned_to': assigned,
                }
            )
        self.stdout.write(self.style.SUCCESS('Seed data created.'))
