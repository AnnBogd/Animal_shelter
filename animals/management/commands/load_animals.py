"""Кастомная management-команда для загрузки тестовых данных из JSON."""

import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from animals.models import AdoptionRequest, Animal


class Command(BaseCommand):
    """Загружает животных и тестовые заявки из JSON-файла в базу данных."""

    help = 'Загружает тестовые данные о животных из JSON-файла'

    def add_arguments(self, parser):
        default_path = Path(settings.BASE_DIR) / 'data' / 'animals.json'
        parser.add_argument(
            '--file',
            type=str,
            default=str(default_path),
            help='Путь к файлу с данными (по умолчанию: data/animals.json)',
        )

    def handle(self, *args, **options):
        file_path = Path(options['file'])

        if not file_path.exists():
            raise CommandError(f'Файл не найден: {file_path}')

        try:
            with open(file_path, encoding='utf-8') as file:
                data = json.load(file)
        except json.JSONDecodeError as err:
            raise CommandError(f'Ошибка чтения JSON: {err}') from err

        animals_data = data.get('animals', [])
        created_animals = 0
        updated_animals = 0
        created_requests = 0

        for item in animals_data:
            requests_data = item.pop('requests', [])
            slug = item.pop('slug')

            animal, created = Animal.objects.update_or_create(
                slug=slug,
                defaults=item,
            )

            if created:
                created_animals += 1
            else:
                updated_animals += 1

            for req in requests_data:
                _, req_created = AdoptionRequest.objects.get_or_create(
                    animal=animal,
                    name=req['name'],
                    phone=req['phone'],
                    defaults={
                        'email': req.get('email'),
                        'comment': req.get('comment'),
                        'is_processed': req.get('is_processed', False),
                    },
                )
                if req_created:
                    created_requests += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Готово! Животных создано: {created_animals}, '
                f'обновлено: {updated_animals}. '
                f'Заявок создано: {created_requests}.'
            )
        )
