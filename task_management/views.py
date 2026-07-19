from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Sum
from django.utils import timezone
from .models import Project, Task, TimeLog, Comment
from .serializers import (
    ProjectSerializer, ProjectListSerializer,
    TaskSerializer, TaskListSerializer,
    TimeLogSerializer, CommentSerializer
)

class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status']
    search_fields = ['name', 'description']
    ordering_fields = ['start_date', 'created_at', 'name']

    def get_queryset(self):
        user = self.request.user
        return Project.objects.filter(
            Q(created_by=user) | Q(team_members=user)
        ).distinct().prefetch_related('tasks', 'team_members')

    def get_serializer_class(self):
        if self.action == 'list':
            return ProjectListSerializer
        return ProjectSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        project = self.get_object()
        tasks = project.tasks.all()

        stats = {
            'total_tasks': tasks.count(),
            'completed_tasks': tasks.filter(status='done').count(),
            'overdue_tasks': tasks.filter(due_date__lt=timezone.now()).exclude(status='done').count(),
            'completion_percentage': project.completion_percentage,
            'total_hours_spent': TimeLog.objects.filter(task__project=project).aggregate(total=Sum('hours_spent'))['total'] or 0,
        }

        return Response(stats)


class TaskViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'assigned_to']
    search_fields = ['title', 'description']
    ordering_fields = ['priority', 'due_date', 'created_at']

    def get_queryset(self):
        queryset = Task.objects.select_related('assigned_to', 'project')

        project_id = self.request.query_params.get('project')
        if project_id:
            queryset = queryset.filter(project_id=project_id)

        show_my = self.request.query_params.get('my_tasks')
        if show_my:
            queryset = queryset.filter(assigned_to=self.request.user)

        return queryset

    def get_serializer_class(self):
        if self.action == 'list':
            return TaskListSerializer
        return TaskSerializer

    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        user = request.user

        dashboard_data = {
            'my_tasks': {
                'total': Task.objects.filter(assigned_to=user).count(),
                'in_progress': Task.objects.filter(assigned_to=user, status='in_progress').count(),
            },
            'recent_tasks': TaskListSerializer(
                Task.objects.filter(assigned_to=user).order_by('-updated_at')[:5],
                many=True
            ).data,
        }

        return Response(dashboard_data)