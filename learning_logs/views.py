from django.shortcuts import render, redirect

from .models import Topic, Entry

from .forms import TopicForm, EntryForm 

from django.contrib.auth.decorators import login_required

from django.http import Http404

@login_required
def index(request):
    """Домашняя страница приложения Журнал путешествий."""
    return render(request, 'learning_logs/index.html')

@login_required
def topics(request):
    """Выводит список тем"""
    topics = Topic.objects.order_by('date_added')
    context = {'topics': topics}
    return render(request, 'learning_logs/topics.html', context)

@login_required
def topic(request, topic_id):
    """Выводит одну тему с её записями."""
    topic = Topic.objects.filter(id=topic_id, owner=request.user).first()
    if topic is None:
        raise Http404
    entries = topic.entry_set.order_by('-date_added')
    context = {'topic': topic, 'entries': entries}
    return render(request, 'learning_logs/topic.html', context)

@login_required
def new_topic(request):
    #adding a new topic
    if request.method != 'POST':
        #Data was not sent; create an empty form
        form = TopicForm()
    else:
        #POST data sent; process the data
        form = TopicForm(data=request.POST)
        if form.is_valid():
            new_topic = form.save(commit=False)
            new_topic.owner = request.user
            new_topic.save()
            return redirect('learning_logs:topics')    
        
    #Вывести пустую или недействительную форму
    context = {'form': form}
    return render(request, 'learning_logs/new_topic.html', context)

@login_required
def new_entry(request, topic_id):
    """Добавить новую запись для темы."""
    topic = Topic.objects.get(id=topic_id)
    
    if topic.owner != request.user:
        raise Http404
    
    if request.method != 'POST':
        # Данные не отправлялись; создаётся пустая форма
        form = EntryForm()
    else:
        # Отправлены данные POST; обработать данные
        form = EntryForm(data=request.POST)
        if form.is_valid():
            new_entry = form.save(commit=False)
            new_entry.topic = topic
            new_entry.save()
            return redirect('learning_logs:topic', topic_id=topic_id)
    
    # Вывести пустую или недействительную форму
    context = {'topic': topic, 'form': form}
    return render(request, 'learning_logs/new_entry.html', context)

@login_required
def edit_entry(request, entry_id):
    """Редактировать существующую запись"""
    entry = Entry.objects.get(id=entry_id)
    topic = entry.topic
    
    if entry.topic.owner != request.user:
        raise Http404
    
    if request.method != 'POST':
        form = EntryForm(instance=entry)
    else:
        form = EntryForm(instance=entry, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('learning_logs:topic', topic_id=topic.id)
        
    context = {'entry': entry, 'topic': topic, 'form': form}
    return render(request, 'learning_logs/edit_entry.html', context)