"""Тесты кастомной management-команды load_animals."""

import json
import pytest
from django.core.management import call_command
from animals.models import AdoptionRequest, Animal


@pytest.mark.django_db
def test_load_animals_command_is_idempotent(tmp_path):
    """Команда загружает данные из JSON и не создает дубликатов при повторе."""
    sample_data = {
        'animals': [
            {
                'name': 'Тестовый Кот',
                'slug': 'test-cat',
                'species': 'cat',
                'breed': 'Метис',
                'gender': 'male',
                'birth_date': '2024-01-01',
                'arrival_date': '2024-05-01',
                'status': 'shelter',
                'adoption_date': None,
                'bio': 'Описание',
                'requests': [
                    {
                        'name': 'Тест Пользователь',
                        'phone': '+70000000000',
                        'email': 'test@example.com',
                        'comment': 'Тест',
                        'is_processed': False,
                    }
                ],
            }
        ]
    }

    json_file = tmp_path / 'test_animals.json'
    json_file.write_text(
        json.dumps(sample_data, ensure_ascii=False), encoding='utf-8')

    call_command('load_animals', file=str(json_file))
    assert Animal.objects.count() == 1
    assert AdoptionRequest.objects.count() == 1

    call_command('load_animals', file=str(json_file))
    assert Animal.objects.count() == 1
    assert AdoptionRequest.objects.count() == 1
