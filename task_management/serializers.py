from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Project, Task, TimeLog, Comment
from django.utils import timezone

class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'full_name']

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username


class TimeLogSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = TimeLog
        fields = '__all__'
        read_only_fields = ['user']


class CommentSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Comment
        fields = '__all__'
        read_only_fields = ['user']


class TaskListSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'title', 'priority', 'status', 'due_date', 'assigned_to_name']


class TaskSerializer(serializers.ModelSerializer):
    assigned_to_details = UserSerializer(source='assigned_to', read_only=True)
    time_logs = TimeLogSerializer(many=True, read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    is_overdue = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_is_overdue(self, obj):
        if obj.due_date and obj.status != 'done':
            return timezone.now() > obj.due_date
        return False


class ProjectListSerializer(serializers.ModelSerializer):
    tasks_count = serializers.IntegerField(source='tasks.count', read_only=True)

    class Meta:
        model = Project
        fields = ['id', 'name', 'status', 'start_date', 'completion_percentage', 'tasks_count']


class ProjectSerializer(serializers.ModelSerializer):
    tasks = TaskListSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    completion_percentage = serializers.FloatField(read_only=True)
    team_members_details = UserSerializer(source='team_members', many=True, read_only=True)

    class Meta:
        model = Project
        fields = '__all__'
        read_only_fields = ['created_by', 'created_at', 'updated_at']