"""Фикстуры для тестирования приложения animals."""

from datetime import date
import pytest
from animals.models import Animal


@pytest.fixture
def shelter_cat(db):
    """Кот, находящийся в приюте."""
    return Animal.objects.create(
        name='Barsik',
        species='cat',
        breed='Сибирская',
        gender='male',
        birth_date=date(2023, 5, 10),
        arrival_date=date(2024, 1, 15),
        status='shelter',
        bio='Ласковый кот',
    )


@pytest.fixture
def shelter_dog(db):
    """Собака, находящаяся в приюте."""
    return Animal.objects.create(
        name='Reks',
        species='dog',
        breed='Овчарка',
        gender='male',
        birth_date=date(2022, 3, 1),
        arrival_date=date(2024, 2, 10),
        status='shelter',
        bio='Умный пес',
    )


@pytest.fixture
def adopted_cat(db):
    """Кошка, которую уже забрали домой."""
    return Animal.objects.create(
        name='Murka',
        species='cat',
        breed='Британская',
        gender='female',
        birth_date=date(2022, 1, 1),
        arrival_date=date(2023, 6, 1),
        status='adopted',
        adoption_date=date(2024, 4, 20),
        bio='Уже дома',
    )
