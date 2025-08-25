from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, viewsets, permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.models import User
from .models import Document, Project, Chapter, Character, ImportedDocument, ProjectCollaborator, WritingTheme, PersonalLibrary, WritingSession, AIAssistanceRequest
from .serializers import DocumentSerializer, ProjectSerializer, ChapterSerializer, CharacterSerializer, ImportedDocumentSerializer, ProjectCollaboratorSerializer, WritingThemeSerializer, PersonalLibrarySerializer, WritingSessionSerializer, AIAssistanceRequestSerializer
# EPUB export endpoint
from django.http import HttpResponse
from ebooklib import epub
import io

@api_view(['GET'])
def export_document_epub(request, document_id):
    try:
        doc = Document.objects.get(pk=document_id)
        book = epub.EpubBook()
        book.set_identifier(str(doc.id))
        book.set_title(doc.title)
        book.set_language('en')
        book.add_author(doc.author.username)

        # Add content as a chapter
        chapter = epub.EpubHtml(title=doc.title, file_name='chapter1.xhtml', lang='en')
        chapter.content = f'<h1>{doc.title}</h1><p>{doc.content}</p>'
        book.add_item(chapter)
        book.spine = ['nav', chapter]
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())

        # Write to bytes
        out = io.BytesIO()
        epub.write_epub(out, book)
        out.seek(0)
        response = HttpResponse(out.read(), content_type='application/epub+zip')
        response['Content-Disposition'] = f'attachment; filename="{doc.title or "document"}.epub"'
        return response
    except Document.DoesNotExist:
        return Response({'error': 'Document not found.'}, status=status.HTTP_404_NOT_FOUND)
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, viewsets, permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.models import User
from .models import Document, Project, Chapter, Character, ImportedDocument, ProjectCollaborator, WritingTheme, PersonalLibrary, WritingSession, AIAssistanceRequest
from .serializers import DocumentSerializer, ProjectSerializer, ChapterSerializer, CharacterSerializer, ImportedDocumentSerializer, ProjectCollaboratorSerializer, WritingThemeSerializer, PersonalLibrarySerializer, WritingSessionSerializer, AIAssistanceRequestSerializer

# User profile endpoint
@api_view(['GET'])
def user_profile(request):
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required.'}, status=status.HTTP_401_UNAUTHORIZED)
    user = request.user
    return Response({
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
    })

# Registration endpoint - DISABLED (admin only)
@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def register(request):
    return Response({'error': 'Registration is disabled. Contact admin to create account.'}, status=status.HTTP_403_FORBIDDEN)

class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated]

class ChapterViewSet(viewsets.ModelViewSet):
    queryset = Chapter.objects.all()
    serializer_class = ChapterSerializer
    permission_classes = [permissions.IsAuthenticated]

class CharacterViewSet(viewsets.ModelViewSet):
    queryset = Character.objects.all()
    serializer_class = CharacterSerializer
    permission_classes = [permissions.IsAuthenticated]

class ImportedDocumentViewSet(viewsets.ModelViewSet):
    queryset = ImportedDocument.objects.all()
    serializer_class = ImportedDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

class ProjectCollaboratorViewSet(viewsets.ModelViewSet):
    queryset = ProjectCollaborator.objects.all()
    serializer_class = ProjectCollaboratorSerializer
    permission_classes = [permissions.IsAuthenticated]

class WritingThemeViewSet(viewsets.ModelViewSet):
    queryset = WritingTheme.objects.all()
    serializer_class = WritingThemeSerializer
    permission_classes = [permissions.IsAuthenticated]

class PersonalLibraryViewSet(viewsets.ModelViewSet):
    queryset = PersonalLibrary.objects.all()
    serializer_class = PersonalLibrarySerializer
    permission_classes = [permissions.IsAuthenticated]

class WritingSessionViewSet(viewsets.ModelViewSet):
    queryset = WritingSession.objects.all()
    serializer_class = WritingSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

class AIAssistanceRequestViewSet(viewsets.ModelViewSet):
    queryset = AIAssistanceRequest.objects.all()
    serializer_class = AIAssistanceRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

# Additional API endpoints for phone app
@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def api_endpoint(request):
    """General API endpoint for connection testing"""
    return Response({'message': 'API is working', 'status': 'connected'})

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def csrf_token(request):
    """CSRF token endpoint"""
    from django.middleware.csrf import get_token
    return Response({'csrfToken': get_token(request)})

@api_view(['GET'])
def stats_endpoint(request):
    """Stats endpoint for phone app"""
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required.'}, status=status.HTTP_401_UNAUTHORIZED)
    
    user_projects = Project.objects.filter(author=request.user).count()
    user_documents = Document.objects.filter(author=request.user).count()
    total_words = sum([doc.word_count or 0 for doc in Document.objects.filter(author=request.user)])
    
    return Response({
        'projects': user_projects,
        'documents': user_documents,
        'total_words': total_words,
        'user': request.user.username
    })

@api_view(['GET', 'POST'])
def reminders_endpoint(request):
    """Reminders endpoint for phone app"""
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required.'}, status=status.HTTP_401_UNAUTHORIZED)
    
    if request.method == 'GET':
        # Return mock reminders for now
        return Response([
            {'id': 1, 'title': 'Write daily', 'description': 'Complete daily writing goal', 'completed': False},
            {'id': 2, 'title': 'Edit chapter 1', 'description': 'Review and edit first chapter', 'completed': True}
        ])
    
    elif request.method == 'POST':
        # Create new reminder
        title = request.data.get('title')
        description = request.data.get('description', '')
        
        # For now, just return success - you can implement actual reminder model later
        return Response({
            'id': 999,
            'title': title,
            'description': description,
            'completed': False
        }, status=status.HTTP_201_CREATED)

@api_view(['GET', 'POST'])
def chapters_endpoint(request, chapter_id=None):
    """Chapters endpoint for phone app"""
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required.'}, status=status.HTTP_401_UNAUTHORIZED)
    
    if request.method == 'GET':
        chapters = Chapter.objects.filter(project__author=request.user)
        return Response([{
            'id': ch.id,
            'title': ch.title,
            'content': ch.content,
            'project_id': ch.project.id
        } for ch in chapters])
    
    elif request.method == 'POST':
        title = request.data.get('title')
        content = request.data.get('content', '')
        project_id = request.data.get('project_id')
        
        try:
            project = Project.objects.get(id=project_id, author=request.user)
            chapter = Chapter.objects.create(
                title=title,
                content=content,
                project=project,
                order=Chapter.objects.filter(project=project).count() + 1
            )
            return Response({
                'id': chapter.id,
                'title': chapter.title,
                'content': chapter.content,
                'project_id': chapter.project.id
            }, status=status.HTTP_201_CREATED)
        except Project.DoesNotExist:
            return Response({'error': 'Project not found.'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET', 'POST'])
def comments_endpoint(request, chapter_id):
    """Comments endpoint for phone app"""
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required.'}, status=status.HTTP_401_UNAUTHORIZED)
    
    if request.method == 'GET':
        # Return mock comments for now
        return Response([
            {'id': 1, 'content': 'Great opening!', 'author': request.user.username, 'chapter_id': chapter_id}
        ])
    
    elif request.method == 'POST':
        content = request.data.get('content')
        return Response({
            'id': 999,
            'content': content,
            'author': request.user.username,
            'chapter_id': chapter_id
        }, status=status.HTTP_201_CREATED)


