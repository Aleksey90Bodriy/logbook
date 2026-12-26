from django.test import TestCase
from .models import Topic, Entry
from .forms import TopicForm, EntryForm


class TopicModelTest(TestCase):
    """Тесты для модели Topic."""

    def setUp(self):
        self.topic = Topic.objects.create(text='Байкал')

    def test_topic_text(self):
        self.assertEqual(self.topic.text, 'Байкал')
        
    def test_topic_date_added_auto(self):
        """Дата заполняется автоматически при создании"""
        self.assertIsNotNone(self.topic.date_added)
        

    def test_topic_str(self):
        self.assertEqual(str(self.topic), 'Байкал')


class EntryModelTest(TestCase):
    """Тесты для модели Entry."""

    def setUp(self):
        self.topic = Topic.objects.create(text='Ергаки')
        self.entry = Entry.objects.create(
            topic=self.topic,
            text='Горный массив в Западном Саяне, вход платный.'
        )

    def test_entry_text(self):
        self.assertEqual(
            self.entry.text,
            'Горный массив в Западном Саяне, вход платный.'
        )

    def test_entry_topic(self):
        self.assertEqual(self.entry.topic, self.topic)

    def test_entry_str(self):
        self.assertIn('Горный массив', str(self.entry))

    def test_topic_has_entries(self):
        self.assertEqual(self.topic.entry_set.count(), 1)
        self.assertEqual(self.topic.entry_set.first(), self.entry)
        
    def test_entry_str_truncated(self):
        """Длинный тест обрезается до 50 символов"""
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
        """Удаление темы каскадно, удоляет её записи"""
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