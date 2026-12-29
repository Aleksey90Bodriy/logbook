from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User


class UserRegistrationTest(TestCase):
    """Тесты регистрации пользователей."""

    def test_register_page_loads(self):
        """Страница регистрации загружается."""
        response = self.client.get(reverse('users:register'))
        self.assertEqual(response.status_code, 200)

    def test_register_valid_data(self):
        """Регистрация с валидными данными создаёт пользователя."""
        response = self.client.post(reverse('users:register'), {
            'username': 'newuser',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
        })
        # После успешной регистрации редирект на главную
        self.assertEqual(response.status_code, 302)
        # Пользователь создан
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_invalid_data(self):
        """Регистрация с несовпадающими паролями не создаёт пользователя."""
        response = self.client.post(reverse('users:register'), {
            'username': 'newuser2',
            'password1': 'TestPass123!',
            'password2': 'WrongPass!',
        })
        # Форма не валидна, редиректа нет
        self.assertEqual(response.status_code, 200)
        # Пользователь не создан
        self.assertFalse(User.objects.filter(username='newuser2').exists())


class UserLoginTest(TestCase):
    """Тесты входа пользователей."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')

    def test_login_page_loads(self):
        """Страница входа загружается."""
        response = self.client.get(reverse('users:login'))
        self.assertEqual(response.status_code, 200)

    def test_login_valid_credentials(self):
        """Вход с правильными данными перенаправляет на главную."""
        response = self.client.post(reverse('users:login'), {
            'username': 'testuser',
            'password': 'TestPass123!',
        })
        self.assertEqual(response.status_code, 302)

    def test_login_invalid_credentials(self):
        """Вход с неправильными данными не пускает."""
        response = self.client.post(reverse('users:login'), {
            'username': 'testuser',
            'password': 'WrongPass!',
        })
        # Страница входа показывается снова
        self.assertEqual(response.status_code, 200)


class UserLogoutTest(TestCase):
    """Тесты выхода пользователей."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')
        self.client.login(username='testuser', password='TestPass123!')

    def test_logout(self):
        """Выход разлогинивает пользователя."""
        response = self.client.post(reverse('users:logout'))
        # После выхода редирект на главную
        self.assertEqual(response.status_code, 302)


class AccessRestrictionTest(TestCase):
    """Тесты ограничения доступа для гостей."""

    def test_guest_redirected_to_login(self):
        """Гость при попытке зайти на защищённую страницу редиректится на вход."""
        response = self.client.get(reverse('learning_logs:topics'))
        # Редирект на страницу входа
        self.assertEqual(response.status_code, 302)
        self.assertIn('login', response.url)

    def test_guest_redirected_from_new_topic(self):
        """Гость не может создать тему."""
        response = self.client.get(reverse('learning_logs:new_topic'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('login', response.url)