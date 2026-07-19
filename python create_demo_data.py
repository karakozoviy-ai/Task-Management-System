import os
import django
import random
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from task_management.models import Project, Task, Comment
from django.utils import timezone

def create_demo_data():
    print("Создание демонстрационных данных...")

    # Создаем пользователей (пропускаем admin, если уже создан)
    if not User.objects.filter(username='developer1').exists():
        developer1 = User.objects.create_user('developer1', 'dev1@example.com', 'dev123')
        developer1.first_name = 'Иван'
        developer1.last_name = 'Петров'
        developer1.save()
    else:
        developer1 = User.objects.get(username='developer1')

    if not User.objects.filter(username='developer2').exists():
        developer2 = User.objects.create_user('developer2', 'dev2@example.com', 'dev123')
        developer2.first_name = 'Мария'
        developer2.last_name = 'Сидорова'
        developer2.save()
    else:
        developer2 = User.objects.get(username='developer2')

    if not User.objects.filter(username='manager').exists():
        manager = User.objects.create_user('manager', 'manager@example.com', 'manager123')
        manager.first_name = 'Алексей'
        manager.last_name = 'Иванов'
        manager.save()
    else:
        manager = User.objects.get(username='manager')

    admin = User.objects.get(username='admin')

    # Создаем проект
    project1 = Project.objects.create(
        name='Разработка CRM системы',
        description='Корпоративная CRM система для управления клиентами',
        status='active',
        start_date='2024-01-15',
        end_date='2024-06-30',
        budget=5000000.00,
        created_by=manager
    )
    project1.team_members.add(developer1, developer2, manager, admin)

    # Создаем задачи
    tasks_data = [
        {
            'title': 'Разработка модуля аутентификации',
            'description': 'JWT аутентификация, refresh токены, восстановление пароля',
            'priority': 'high',
            'status': 'done',
            'assigned_to': developer1,
            'estimated_hours': 32,
            'actual_hours': 28
        },
        {
            'title': 'Создание REST API для клиентов',
            'description': 'CRUD для управления клиентской базой с фильтрацией',
            'priority': 'high',
            'status': 'in_progress',
            'assigned_to': developer2,
            'estimated_hours': 40
        },
        {
            'title': 'Разработка дашборда аналитики',
            'description': 'Интерактивный дашборд с графиками и метриками',
            'priority': 'high',
            'status': 'in_progress',
            'assigned_to': developer1,
            'estimated_hours': 48
        },
        {
            'title': 'Интеграция с почтовым сервисом',
            'description': 'Подключение SendGrid для уведомлений',
            'priority': 'medium',
            'status': 'todo',
            'assigned_to': developer2,
            'estimated_hours': 24
        },
        {
            'title': 'Оптимизация запросов к БД',
            'description': 'Анализ и оптимизация медленных запросов',
            'priority': 'medium',
            'status': 'todo',
            'assigned_to': developer1,
            'estimated_hours': 16
        },
    ]

    for task_data in tasks_data:
        Task.objects.create(
            project=project1,
            due_date=timezone.now() + timedelta(days=random.randint(3, 21)),
            **task_data
        )

    print("✅ Демо-данные успешно созданы!")
    print("\n" + "="*50)
    print("ДАННЫЕ ДЛЯ ВХОДА:")
    print("="*50)
    print("Admin: admin / admin123")
    print("Manager: manager / manager123")
    print("Dev1: developer1 / dev123")
    print("Dev2: developer2 / dev123")
    print("="*50)
    print("\n📌 API endpoints:")
    print("  http://127.0.0.1:8000/api/")
    print("  http://127.0.0.1:8000/admin/")

if __name__ == '__main__':
    create_demo_data()