"""Тесты моделей приложения animals."""

from datetime import timedelta
import pytest
from django.utils import timezone
from animals.models import Animal


@pytest.mark.django_db
def test_animal_slug_auto_generation_and_uniqueness():
    """Проверка автоматического создания уникального слага при дублях."""
    today = timezone.now().date()
    first = Animal.objects.create(
        name='Buddy',
        species='dog',
        gender='male',
        birth_date=today,
        arrival_date=today,
        bio='Первый',
    )
    second = Animal.objects.create(
        name='Buddy',
        species='dog',
        gender='male',
        birth_date=today,
        arrival_date=today,
        bio='Второй',
    )
    assert first.slug == 'buddy'
    assert second.slug == 'buddy-1'


@pytest.mark.django_db
@pytest.mark.parametrize(
    'days_ago, expected_suffix',
    [
        (400, '1 год'),
        (800, '2 года'),
        (2000, '5 лет'),
        (65, '2 месяца'),
        (10, '10 дней'),
        (0, 'новорожденный'),
    ],
)
def test_animal_age_declension(days_ago, expected_suffix):
    """Проверка правильного склонения возраста животного."""
    today = timezone.now().date()
    animal = Animal.objects.create(
        name='Test',
        species='cat',
        gender='female',
        birth_date=today - timedelta(days=days_ago),
        arrival_date=today,
        bio='Тест возраста',
    )
    assert animal.age == expected_suffix
