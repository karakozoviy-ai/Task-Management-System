from django.contrib import admin
from django.utils.html import format_html
from .models import Project, Task, TimeLog, Comment

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'status_colored', 'start_date', 'end_date', 'completion_bar']
    list_filter = ['status', 'start_date']
    search_fields = ['name', 'description']
    filter_horizontal = ['team_members']

    def status_colored(self, obj):
        colors = {
            'planning': 'blue',
            'active': 'green',
            'completed': 'gray',
            'on_hold': 'orange'
        }
        return format_html(
            '<span style="color: {};">{}</span>',
            colors.get(obj.status, 'black'),
            obj.get_status_display()
        )
    status_colored.short_description = 'Статус'

    def completion_bar(self, obj):
        percentage = obj.completion_percentage
        return format_html(
            '<div style="width:100px;background:#eee;border-radius:5px;">'
            '<div style="width:{}%;background:{};height:20px;border-radius:5px;"></div>'
            '<span>{}%</span></div>',
            percentage,
            'green' if percentage > 80 else 'orange' if percentage > 50 else 'red',
            percentage
        )
    completion_bar.short_description = 'Прогресс'


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'priority', 'status', 'assigned_to', 'due_date']
    list_filter = ['status', 'priority', 'project']
    search_fields = ['title', 'description']
    raw_id_fields = ['assigned_to', 'project']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('project', 'assigned_to')


@admin.register(TimeLog)
class TimeLogAdmin(admin.ModelAdmin):
    list_display = ['task', 'user', 'hours_spent', 'logged_at']
    list_filter = ['logged_at', 'user']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['task', 'user', 'created_at', 'content_preview']

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Комментарий'