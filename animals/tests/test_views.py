"""Тесты представлений (views) и форм приложения animals."""

import pytest
from django.core import mail
from django.urls import reverse
from animals.models import AdoptionRequest


@pytest.mark.django_db
def test_home_view_context(client, shelter_cat, shelter_dog, adopted_cat):
    """Главная страница корректно считает статистику и выводит животных."""
    url = reverse('animals:home')
    response = client.get(url)
    assert response.status_code == 200
    assert response.context['shelter_count'] == 2
    assert response.context['adopted_count'] == 1
    assert adopted_cat not in response.context['recent_animals']


@pytest.mark.django_db
def test_catalog_filtering_and_search(
        client, shelter_cat, shelter_dog, adopted_cat):
    """Каталог показывает животных в приюте и фильтрует по виду и имени."""
    url = reverse('animals:catalog')
    response = client.get(url)
    animals = list(response.context['animals'])
    assert shelter_cat in animals
    assert shelter_dog in animals
    assert adopted_cat not in animals
    response = client.get(url, {'species': 'dog'})
    assert list(response.context['animals']) == [shelter_dog]
    response = client.get(url, {'q': 'bar'})
    assert list(response.context['animals']) == [shelter_cat]


@pytest.mark.django_db
def test_stories_view_shows_only_adopted(client, shelter_cat, adopted_cat):
    """Страница историй выводит только пристроенных животных."""
    url = reverse('animals:stories')
    response = client.get(url)
    assert response.status_code == 200
    assert list(response.context['animals']) == [adopted_cat]


@pytest.mark.django_db
def test_animal_detail_view(client, shelter_cat):
    """Детальная страница животного открывается и отдает 404, если его нет."""
    url = reverse('animals:animal_detail', kwargs={'pk': shelter_cat.pk})
    response = client.get(url)
    assert response.status_code == 200
    assert response.context['animal'] == shelter_cat
    not_found_url = reverse('animals:animal_detail', kwargs={'pk': 9999})
    assert client.get(not_found_url).status_code == 404


@pytest.mark.django_db
def test_adopt_request_create_valid(client, shelter_cat, settings):
    """Успешная отправка заявки создает запись в БД, шлет email и редирект."""
    settings.ADMIN_EMAIL = 'admin@example.com'
    url = reverse('animals:adopt_request', kwargs={'pk': shelter_cat.pk})
    form_data = {
        'name': 'Елена',
        'phone': '+79991112233',
        'email': 'elena@example.com',
        'comment': 'Хочу забрать Барсика',
    }

    response = client.post(url, data=form_data)
    assert response.status_code == 302
    assert response.url == reverse('animals:thanks')
    assert AdoptionRequest.objects.count() == 1
    created_req = AdoptionRequest.objects.first()
    assert created_req.animal == shelter_cat
    assert created_req.name == 'Елена'
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ['admin@example.com']
    assert shelter_cat.name in mail.outbox[0].subject
    assert 'Елена' in mail.outbox[0].body


@pytest.mark.django_db
def test_adopt_request_create_invalid(client, shelter_cat):
    """Пустая форма не создает заявку и не отправляет письмо."""
    url = reverse('animals:adopt_request', kwargs={'pk': shelter_cat.pk})
    response = client.post(url, data={})
    assert response.status_code == 200
    assert AdoptionRequest.objects.count() == 0
    assert len(mail.outbox) == 0
