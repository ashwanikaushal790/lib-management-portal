from django.core.management.base import BaseCommand
from users.models import Permission, Role


class Command(BaseCommand):
    help = 'Set up initial roles and permissions for the library management system'

    def handle(self, *args, **options):
        self.stdout.write('Setting up roles and permissions...')

        # Create Permissions
        permissions_data = [
            {
                'name': 'Search Books',
                'codename': 'search_books',
                'description': 'Permission to search and view books'
            },
            {
                'name': 'Borrow Books',
                'codename': 'borrow_books',
                'description': 'Permission to borrow books from library'
            },
            {
                'name': 'Manage Books',
                'codename': 'manage_books',
                'description': 'Permission to add, update, and delete books'
            },
            {
                'name': 'Manage Users',
                'codename': 'manage_users',
                'description': 'Permission to manage users and their roles'
            },
        ]

        permissions = {}
        for perm_data in permissions_data:
            perm, created = Permission.objects.get_or_create(
                codename=perm_data['codename'],
                defaults=perm_data
            )
            permissions[perm_data['codename']] = perm
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created permission: {perm.name}'))
            else:
                self.stdout.write(f'Permission already exists: {perm.name}')

        # Create Roles
        roles_data = [
            {
                'name': 'guest',
                'permission': permissions['search_books'],
                'description': 'Guest users can only search for books'
            },
            {
                'name': 'normal',
                'permission': permissions['borrow_books'],
                'description': 'Normal users can search and borrow books'
            },
            {
                'name': 'admin',
                'permission': permissions['manage_books'],
                'description': 'Admin users can manage books and users'
            },
        ]

        for role_data in roles_data:
            role, created = Role.objects.get_or_create(
                name=role_data['name'],
                defaults=role_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created role: {role.name}'))
            else:
                self.stdout.write(f'Role already exists: {role.name}')

        self.stdout.write(self.style.SUCCESS('Successfully set up roles and permissions!'))
