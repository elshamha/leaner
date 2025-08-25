from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from writer.models import Document, Project

class Command(BaseCommand):
    help = 'Test the Google Docs editor functionality'

    def handle(self, *args, **options):
        # Create or get a test user
        user, created = User.objects.get_or_create(
            username='testuser',
            defaults={'email': 'test@example.com'}
        )
        
        if created:
            user.set_password('testpass123')
            user.save()
            self.stdout.write(self.style.SUCCESS('Created test user: testuser/testpass123'))
        else:
            self.stdout.write(self.style.SUCCESS('Using existing test user: testuser'))
        
        # Create a test document
        document, doc_created = Document.objects.get_or_create(
            title='Test Google Docs Document',
            author=user,
            defaults={
                'content': '<h1>Welcome to the Google Docs Editor</h1><p>This is a test document with <strong>bold text</strong> and <em>italic text</em>.</p><ul><li>Bullet point 1</li><li>Bullet point 2</li></ul>'
            }
        )
        
        if doc_created:
            self.stdout.write(self.style.SUCCESS(f'Created test document: {document.id}'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Using existing test document: {document.id}'))
        
        # Create a test project
        project, proj_created = Project.objects.get_or_create(
            title='Test Writing Project',
            author=user,
            defaults={
                'description': 'A test project for the Google Docs editor'
            }
        )
        
        if proj_created:
            self.stdout.write(self.style.SUCCESS(f'Created test project: {project.id}'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Using existing test project: {project.id}'))
        
        # Test URLs
        self.stdout.write(self.style.SUCCESS('\n=== Test URLs ==='))
        self.stdout.write(f'New document: http://127.0.0.1:8001/writer/docs-editor/')
        self.stdout.write(f'Edit document: http://127.0.0.1:8001/writer/docs-editor/{document.id}/')
        self.stdout.write(f'Project editor: http://127.0.0.1:8001/writer/projects/{project.id}/docs-editor/')
        
        self.stdout.write(self.style.SUCCESS('\n=== Login Credentials ==='))
        self.stdout.write(f'Username: testuser')
        self.stdout.write(f'Password: testpass123')
        self.stdout.write(f'Admin: http://127.0.0.1:8001/admin/')
        self.stdout.write(f'Login: http://127.0.0.1:8001/accounts/login/')
        
        self.stdout.write(self.style.SUCCESS('\n✅ Google Docs Editor setup complete!'))