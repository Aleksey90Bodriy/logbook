from django.test import TestCase
from .models import Topic, Entry
from .forms import TopicForm, EntryForm
from django.urls import reverse
from django.contrib.auth.models import User

class TopicModelTest(TestCase):
    """Тесты для модели Topic."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.topic = Topic.objects.create(text='Байкал', owner=self.user)

    def test_topic_text(self):
        # Проверяем, что поле text сохраняет переданное значение.
        self.assertEqual(self.topic.text, 'Байкал')
        
    def test_topic_date_added_auto(self):
        """Дата заполняется автоматически при создании"""
        self.assertIsNotNone(self.topic.date_added)
        

    def test_topic_str(self):
        # Проверяем, что __str__ возвращает название темы.
        self.assertEqual(str(self.topic), 'Байкал')


class EntryModelTest(TestCase):
    """Тесты для модели Entry."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.topic = Topic.objects.create(text='Ергаки', owner=self.user)
        self.entry = Entry.objects.create(topic=self.topic, text='Горный массив в Западном Саяне, вход платный.')

    def test_entry_text(self):
        # Проверяем, что поле text записи сохраняет переданное значение.
        self.assertEqual(
            self.entry.text,
            'Горный массив в Западном Саяне, вход платный.'
        )

    def test_entry_topic(self):
        # Проверяем, что запись привязана к нужной теме (внешний ключ).
        self.assertEqual(self.entry.topic, self.topic)

    def test_entry_str(self):
        # Проверяем, что __str__ возвращает начало текста записи.
        self.assertIn('Горный массив', str(self.entry))

    def test_topic_has_entries(self):
        # Проверяем обратную связь: у темы есть одна запись, и это наша запись.
        self.assertEqual(self.topic.entry_set.count(), 1)
        self.assertEqual(self.topic.entry_set.first(), self.entry)
        
    def test_entry_str_truncated(self):
        """Длинный текст обрезается до 50 символов"""
        long_entry = Entry.objects.create(
            topic=self.topic,
            text="a"*100
        )
        self.assertEqual(str(long_entry), 'a' * 50 + '...')
        
    def test_date_added_updated_auto(self):
        """Обе даты заполнены, date_updated >= date_added."""
        self.assertIsNotNone(self.entry.date_added)
        self.assertIsNotNone(self.entry.date_updated)
        self.assertGreaterEqual(self.entry.date_updated, self.entry.date_added)    
        
    def test_cascade_delete(self):
        """Удаление темы каскадно удаляет её записи"""
        self.assertEqual(Entry.objects.count(), 1)
        self.topic.delete()
        self.assertEqual(Entry.objects.count(), 0)
        
class TopicFormTest(TestCase):
    """Тесты для формы TopicForm"""
    def test_form_only_text_field(self):
        """Форма содержит только поле text."""
        form = TopicForm()
        self.assertIn('text', form.fields)
        self.assertEqual(list(form.fields.keys()), ['text'])
        
    def test_form_valid_data(self):
        """форма валидна при корректном тексте"""
        form = TopicForm(data={'text': 'Новая тема'})
        self.assertTrue(form.is_valid())
        
    def test_form_empty_data_invalid(self):
        """форма невалидна при пустом тексте"""
        form = TopicForm(data={'text': ''})
        self.assertFalse(form.is_valid())
        self.assertIn('text', form.errors)
        
    def test_form_text_too_long_invalid(self):
        """форма невалидна если текст длиннее 200 символов"""
        form = TopicForm(data={'text': 'a' * 201})
        self.assertFalse(form.is_valid())
        self.assertIn('text', form.errors)
        
class EntryFormTest(TestCase):
    """тесты для формы Entry"""
    def test_form_fields(self): #проверяем поле text
        form = EntryForm()
        self.assertEqual(list(form.fields.keys()), ['text'])

    def test_form_valid_data(self): #валидация формы
        form = EntryForm(data={'text': 'Новая запись'})
        self.assertTrue(form.is_valid())
        
    def test_form_empty_data_invalid(self):
        # Проверяем, что пустой текст не проходит валидацию и есть ошибка поля text.
        form = EntryForm(data={'text': ''})
        self.assertFalse(form.is_valid())
        self.assertIn('text', form.errors)
    
class LearningLogsViewsTest(TestCase):
    """Тесты представления приложения learning_logs"""
    
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.topic = Topic.objects.create(text='Тема для текста', owner=self.user)
        self.entry = Entry.objects.create(topic=self.topic, text='Текст записи')
        self.client.login(username='testuser', password='testpass123')
        
    def test_index_view(self):
        # Главная страница открывается (200) и использует шаблон index.html.
        response = self.client.get(reverse('learning_logs:index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'learning_logs/index.html')
    
    def test_topic_view(self):
        # Страница списка тем открывается (200), использует topics.html и показывает нашу тему.
        response = self.client.get(reverse('learning_logs:topics'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'learning_logs/topics.html')
        self.assertContains(response, self.topic.text)
        
    def test_topic_detail_view(self):
        # Страница одной темы открывается (200), использует topic.html и показывает тему и её запись.
        url = reverse('learning_logs:topic', args=[self.topic.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'learning_logs/topic.html')
        self.assertContains(response, self.topic.text)
        self.assertContains(response, self.entry.text)
        
    def test_new_topic_get(self):
        # GET-запрос на создание темы возвращает форму TopicForm в шаблоне new_topic.html.
        response = self.client.get(reverse('learning_logs:new_topic'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'learning_logs/new_topic.html')
        self.assertIsInstance(response.context['form'], TopicForm)

    def test_new_topic_post_valid(self):
        # Валидный POST создаёт новую тему и перенаправляет на список тем.
        response = self.client.post(
            reverse('learning_logs:new_topic'),
            data={'text': 'Новая тема'}
        )
        self.assertRedirects(response, reverse('learning_logs:topics'))
        self.assertTrue(Topic.objects.filter(text='Новая тема').exists())

    def test_new_topic_post_invalid(self):
        # Невалидный POST не сохраняет тему и возвращает страницу с ошибками формы.
        response = self.client.post(reverse('learning_logs:new_topic'), data={'text': ''})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'learning_logs/new_topic.html')
        self.assertFalse(response.context['form'].is_valid())
        
    def test_new_entry_get(self):
        # GET-запрос на добавление записи возвращает форму EntryForm в шаблоне new_entry.html.
        response = self.client.get(reverse('learning_logs:new_entry', args=[self.topic.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'learning_logs/new_entry.html')
        self.assertIsInstance(response.context['form'], EntryForm)
        
    def test_new_entry_post_valid(self):
        # Валидный POST создаёт запись в выбранной теме и перенаправляет на её страницу.
        response = self.client.post(
            reverse('learning_logs:new_entry', args=[self.topic.id]),
            data={'text': 'Еще одна запись'},
        )
        self.assertRedirects(response, reverse('learning_logs:topic', args=[self.topic.id]))
        self.assertTrue(Entry.objects.filter(topic=self.topic, text='Еще одна запись').exists())
        
    def test_new_entry_post_invalid(self):
        # Невалидный POST не сохраняет запись и возвращает форму с ошибками.
        response = self.client.post(
            reverse('learning_logs:new_entry', args=[self.topic.id]),
            data={'text': ''}, 
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response,'learning_logs/new_entry.html')
        self.assertFalse(response.context['form'].is_valid())
    
    def test_edit_entry_get(self):
        # GET-запрос открывает страницу редактирования с текущим текстом записи.
        response = self.client.get(reverse('learning_logs:edit_entry', args=[self.entry.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'learning_logs/edit_entry.html')
        self.assertContains(response, self.entry.text)
        
    def test_edit_entry_post_valid(self):
        # Валидный POST обновляет текст записи и перенаправляет на страницу темы.
        response = self.client.post(
            reverse('learning_logs:edit_entry', args=[self.entry.id]),
            data={'text': 'Обновленный текст'}            
        )
        self.assertRedirects(response, reverse('learning_logs:topic', args=[self.topic.id]))
        self.entry.refresh_from_db()
        self.assertEqual(self.entry.text, 'Обновленный текст')
        
    def test_edit_entry_post_invalid(self):
        # Невалидный POST возвращает форму с ошибками и не изменяет запись в базе.
        response = self.client.post(
            reverse('learning_logs:edit_entry', args=[self.entry.id]),
            data={'text': ''}
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'learning_logs/edit_entry.html')
        self.entry.refresh_from_db()
        self.assertEqual(self.entry.text, 'Текст записи')
