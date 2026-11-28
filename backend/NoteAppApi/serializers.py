from rest_framework import serializers
from django.contrib.auth import get_user_model
from . models import Note, Contact, Task, TaskItem, Lecture, Tutorial
from django.utils import timezone


User = get_user_model

class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ['id', 'title', 'content', 'created_at', 'modified_at']
        read_only_fields = [ 'created_at', 'modified_at']
        

        
class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = ["id", "author", "email", "phone", "message", "created_at"]
        read_only_fields = ["created_at"]
        



class TaskItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskItem
        fields = [
            "id",
            "description",
            "date",
            "start_time",
            "end_time",
            "completed",
            "order",
        ]
        read_only_fields = [
            "id",
        ]


class TaskSerializer(serializers.ModelSerializer):
    items = TaskItemSerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "todo_title",
            "timetable_type",
            "week_start",
            "week_end",
            "completed",
            "reminder_enabled",
            "items",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "completed",
            "created_at",
        ]     

    
    
class LectureSerializer(serializers.ModelSerializer):

    class Meta:
        model = Lecture
        fields = ["id", "lecture", "transcript", "created_at"]
          
    
class TutorialSerializer(serializers.ModelSerializer):
    
  class Meta:  
    model = Tutorial
    fields = ["id", "youtube_title", "youtube_text", "youtube_link", "transcript", "created_at"]
    # read_only_fields = ["created_at"]
    
    




