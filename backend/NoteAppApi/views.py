from django.shortcuts import render
from .serializers import NoteSerializer, ContactSerializer, TaskSerializer, LectureSerializer, TutorialSerializer, SubscriptionSerializer, TaskItemSerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import Note, Contact, Tutorial, Subscription,  Quiz, QuizQuestion, QuizAnswer, PackagePurchase, UserCreditBalance, CreditTransaction, Task, TaskItem
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.serializers import ModelSerializer
from django.db.models import Q
from .audio import generate_lecture_note
import time
from datetime import timedelta
from datetime import time as datetime_time
from datetime import datetime as datetime_datetime
from .quiz_generator import generate_quiz, save_generated_quiz
from django.db import IntegrityError, transaction
from openai import OpenAI
from django.http import JsonResponse
import json
import os
import re
import requests
from langdetect import detect
from groq import Groq, RateLimitError
from .models import Task, Lecture
import traceback
import assemblyai as aai
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import uuid
import threading
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.utils.http import urlsafe_base64_decode
from .email_utils import send_brevo_email
import resend
import smtplib
import socket
from django.core.mail import get_connection
from .permissions import HasPremiumSubscription, HasTestingAccess
from .credit_services import (
    consume_credit,
    get_or_create_credit_balance,
    InsufficientCredits,
)
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from .subscription import user_has_premium
from django.utils import timezone
import hashlib
import hmac
# from NoteAppApi.ml.indexing import index_note

# Create your views here.

User = get_user_model()






# ==========================================
# CREDIT BALANCE AND HISTORY
# ==========================================

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def credit_balance_view(request):
    """Return the authenticated user's current credit balances."""

    balance, _ = UserCreditBalance.objects.get_or_create(
        user=request.user
    )

    return Response({
        "audio_credits": balance.audio_credits,
        "youtube_credits": balance.youtube_credits,
        "quiz_credits": balance.quiz_credits,
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def package_purchase_history_view(request):
    """Return the authenticated user's package purchase history."""

    purchases = (
        PackagePurchase.objects
        .filter(user=request.user)
        .select_related("package")
        .order_by("-created_at")
    )

    data = [
        {
            "id": purchase.id,
            "package": purchase.package.code,
            "amount_paid": str(purchase.amount_paid),
            "status": purchase.status,
            "purchase_date": (
                purchase.purchased_at or purchase.created_at
            ),
        }
        for purchase in purchases
    ]

    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def credit_transaction_history_view(request):
    """Return the authenticated user's credit transaction history."""

    transactions = (
        CreditTransaction.objects
        .filter(user=request.user)
        .select_related("purchase__package")
        .order_by("-created_at")
    )

    data = [
        {
            "id": transaction.id,
            "feature": transaction.feature,
            "transaction_type": transaction.transaction_type,
            "package": (
                transaction.purchase.package.code
                if transaction.purchase
                else None
            ),
            "amount": transaction.amount,
            "balance_after": transaction.balance_after,
            "description": transaction.description,
            "created_at": transaction.created_at,
        }
        for transaction in transactions
    ]

    return Response(data)



@api_view(["GET"])
def test_email(request):
    try:
        resend.Emails.send({
        "from": settings.FROM_EMAIL,
        "to": ["isaacharu17@gmail.com"],
        "subject": "Resend Test",
        "html": "<h2>Hello from SmartNotes</h2>"
        
    })
        return JsonResponse({"success": True})
    except Exception as e:
        return Response({"error": str(e)}, status=500)
        
    
    

@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def request_password_reset(request):
    try:
        email = request.data.get("email")
        if not email:
            return Response(
                {"error": "Email is required"},
                status=400
            )
        user = User.objects.filter(email=email).first()
        if not user:
            return Response(
                {"error": "No account found with this email"},
                status=404
            )
        # Generate uid and token
        uidb64 = urlsafe_base64_encode(
            force_bytes(user.pk)
        )
        token = default_token_generator.make_token(user)
        # Frontend reset page URL
        reset_link = (
            f"https://smartnotes.cv/auth/reset-password/"
            f"{uidb64}/{token}"
        )
        # Send email using Resend
        send_reset_email(
            to_email=user.email,
            reset_link=reset_link
        )
        return Response({
            "message": "Password reset email sent successfully"
        })
    except Exception as e:
        print("PASSWORD RESET ERROR:", str(e))
        return Response(
            {"error": str(e)},
            status=500
        )



resend.api_key = settings.RESEND_API_KEY



resend.api_key = settings.RESEND_API_KEY

def send_reset_email(to_email, reset_link):
    resend.Emails.send({
        "from": settings.FROM_EMAIL,
        "to": [to_email],
        "subject": "Reset Your SmartNotes Password",
        "html": f"""
        <div style="
            font-family: Arial, sans-serif;
            max-width: 600px;
            margin: 0 auto;
            padding: 30px;
            background-color: #f7f7f7;
        ">
            <div style="
                background-color: #00030E;
                padding: 30px;
                border-radius: 12px;
                text-align: center;
            ">
                <h2 style="
                    color: #FFB300;
                    margin-bottom: 10px;
                ">
                    SmartNotes
                </h2>

                <p style="
                    color: #FFFFFF;
                    font-size: 16px;
                ">
                    Password Reset
                </p>

                <p style="
                    color: #CCCCCC;
                    font-size: 14px;
                    line-height: 1.6;
                ">
                    We received a request to reset your SmartNotes
                    password. Tap the button below to create a new password.
                </p>

                <a
                    href="{reset_link}"
                    style="
                        display: inline-block;
                        background-color: #FFB300;
                        color: #00030E;
                        padding: 14px 24px;
                        border-radius: 8px;
                        text-decoration: none;
                        font-weight: bold;
                        font-size: 14px;
                        margin-top: 15px;
                    "
                >
                    Reset Password
                </a>

                <p style="
                    color: #777980;
                    font-size: 12px;
                    line-height: 1.5;
                    margin-top: 25px;
                ">
                    If you did not request a password reset, you can safely
                    ignore this email.
                </p>
            </div>
        </div>
        """
    })




@api_view(["POST"])
@permission_classes([AllowAny])
def reset_password(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
        if not default_token_generator.check_token(user, token):
            return JsonResponse({"error": "Invalid token"}, status=400)
        new_password = request.data.get("password")
        user.set_password(new_password)
        user.save()
        return JsonResponse({"message": "Password reset successful"})
    except Exception:
        return JsonResponse({"error": "Invalid request"}, status=400)



# client = Groq(api_key="")
# res = client.chat.completions.create(
#     model="llama-3.1-8b-instant",
#             messages=[
#                 {"role": "user", "content": "Who are you"}
#             ],
# )
# print(res.choices[0].message.content)


import socket
# Force IPv4
def force_ipv4():
    orig_getaddrinfo = socket.getaddrinfo
    def new_getaddrinfo(*args, **kwargs):
        return [res for res in orig_getaddrinfo(*args, **kwargs) if res[0] == socket.AF_INET]
    socket.getaddrinfo = new_getaddrinfo
force_ipv4()


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_notes(request):
    query = request.GET.get('q', '')
    notes = Note.objects.filter(
        user=request.user
    ).filter(
        Q(title__icontains=query) | Q(content__icontains=query)
    ).order_by('modified_at')
    serializer = NoteSerializer(notes, many=True)
    return Response(serializer.data)




@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_tasks(request):
    print("SEARCH VIEW HIT")
    query = request.GET.get('q', '').strip()
    if not query:
        return Response([])
    tasks = Task.objects.filter(user=request.user)
    try:
        # Try date search
        date_obj = datetime_time.strptime(query, "%Y-%m-%d").date()
        tasks = tasks.filter(created_at__date=date_obj)
    except ValueError:
        # Text search
        tasks = tasks.filter(
            Q(todo_title__icontains=query) |
            Q(todo_list__icontains=query)
        )
    tasks = tasks.order_by('-created_at')
    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data)
from django.db.models import Q

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_tutorials(request):
    query = request.GET.get("q", "").strip()

    if not query:
        return Response([])

    tutorials = (
        Tutorial.objects
        .filter(user=request.user)
        .filter(
            Q(youtube_title__icontains=query) |
            Q(youtube_text__icontains=query)
        )
        .order_by("-created_at")
    )

    serializer = TutorialSerializer(tutorials, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_lectures(request):
    try:
        query = request.GET.get('q', '').strip()
        print("QUERY:", query)
        if not query:
            return Response([])
        lectures = Lecture.objects.filter(user=request.user)
        # ✅ Handle FULL DATE (YYYY-MM-DD)
        if len(query) == 10:
            try:
                date_obj = datetime_time.strptime(query, "%Y-%m-%d").date()
                lectures = lectures.filter(created_at__date=date_obj)
            except ValueError:
                lectures = Lecture.objects.none()
        # ✅ Handle YEAR-MONTH (YYYY-MM)
        elif len(query) == 7:
            lectures = lectures.filter(created_at__startswith=query)
        # ✅ Handle YEAR only (YYYY)
        elif len(query) == 4:
            lectures = lectures.filter(created_at__year=query)
        # ✅ Otherwise → TEXT SEARCH
        else:
            lectures = lectures.filter(
                Q(lecture__icontains=query)
            )
        lectures = lectures.order_by('-created_at')
        serializer = LectureSerializer(lectures, many=True)
        return Response(serializer.data)
    except Exception as e:
        print("SEARCH ERROR:", str(e))
        traceback.print_exc()
        return Response({"error": "Server error"}, status=500)









class NoteListCreate(generics.ListCreateAPIView):
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Note.objects.filter(
            user=self.request.user,
            is_deleted=False
        ).order_by("-created_at")
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

        # index_note(note)
        
        
class ContactListCreate(generics.ListCreateAPIView):
    serializer_class = ContactSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Contact.objects.filter(
            user=self.request.user
        ).order_by("-created_at")
        
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class NoteDeleteView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Note.objects.filter(user=self.request.user)
    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.save()



class NoteUpdateView(generics.UpdateAPIView):
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Note.objects.filter(user=self.request.user)


class NoteDetailView(generics.RetrieveAPIView):
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Note.objects.filter(user=self.request.user, is_deleted=False)
    




# ============================================================
# VALIDATE TIMETABLE TITLE
# ============================================================

def validate_timetable_title(title):
    if not isinstance(title, str) or not title.strip():
        return None, "A timetable title is required."

    title = title.strip()

    if len(title) > 150:
        return None, "The title cannot exceed 150 characters."

    return title, None


# ============================================================
# VALIDATE DATE STRING
# ============================================================

def parse_date(value, field_name):
    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must be a date in YYYY-MM-DD format."
        )

    try:
        return datetime_datetime.strptime(
            value, "%Y-%m-%d"
        ).date()

    except ValueError:
        raise ValueError(
            f"{field_name} must be a valid date in YYYY-MM-DD format."
        )

# ============================================================
# VALIDATE TIME STRING
# ============================================================

def parse_time(value, field_name):
    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must be a time in HH:MM format."
        )

    try:
        return datetime_datetime.strptime(
            value, "%H:%M"
        ).time()

    except ValueError:
        raise ValueError(
            f"{field_name} must be a valid time in HH:MM format."
        )



# def parse_time(value):
#     if not isinstance(value, str):
#         return None

#     for time_format in ("%H:%M", "%H:%M:%S"):
#         try:
#             return datetime_datetime.strptime(value, time_format).time()
#         except ValueError:
#             continue

#     return None


# ============================================================
# VALIDATE ACTIVITY LIST
# ============================================================

def validate_timetable_items(items, timetable_type, week_start, week_end):
    """
    Validate manually scheduled activities.

    Returns:
        cleaned_items, error_message
    """

    if not isinstance(items, list) or not items:
        return None, "Provide at least one activity."

    cleaned_items = []

    for index, item in enumerate(items, start=1):

        if not isinstance(item, dict):
            return None, f"Activity {index} must be an object."

        description = item.get("description")

        if not isinstance(description, str) or not description.strip():
            return None, (
                f"Activity {index} must have a description."
            )

        try:
            item_date = parse_date(
                item.get("date"),
                f"Activity {index} date",
            )

            start_time = parse_time(
                item.get("start_time"),
                f"Activity {index} start_time",
            )

            end_time = parse_time(
                item.get("end_time"),
                f"Activity {index} end_time",
            )

        except ValueError as exc:
            return None, str(exc)

        if end_time <= start_time:
            return None, (
                f"Activity {index}: end time must be later "
                "than start time."
            )

        # ----------------------------------------------------
        # Validate activity date against timetable type
        # ----------------------------------------------------

        if timetable_type == "daily":

            if item_date != week_start:
                return None, (
                    f"Activity {index} must be scheduled for "
                    "the selected daily timetable date."
                )

        elif timetable_type == "weekly":

            if not week_start <= item_date <= week_end:
                return None, (
                    f"Activity {index} must fall between "
                    f"{week_start} and {week_end}."
                )

        cleaned_items.append({
            "description": description.strip(),
            "date": item_date,
            "start_time": start_time,
            "end_time": end_time,
            "order": index,
        })

    return cleaned_items, None




# ============================================================
# CREATE DAILY TIMETABLE
# ============================================================

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_daily_timetable(request):

    title, title_error = validate_timetable_title(
        request.data.get("title")
    )

    if title_error:
        return Response(
            {"error": title_error},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        timetable_date = parse_date(
            request.data.get("date"),
            "date",
        )

    except ValueError as exc:
        return Response(
            {"error": str(exc)},
            status=status.HTTP_400_BAD_REQUEST,
        )
        
        
    reminder_enabled = request.data.get("reminder_enabled", False)

    if not isinstance(reminder_enabled, bool):
        return Response(
           {"error": "reminder_enabled must be true or false."},
           status=status.HTTP_400_BAD_REQUEST,
        )

    cleaned_items, items_error = validate_timetable_items(
        items=request.data.get("items"),
        timetable_type="daily",
        week_start=timetable_date,
        week_end=timetable_date,
    )

    if items_error:
        return Response(
            {"error": items_error},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        with transaction.atomic():

           
            # ------------------------------------------------
            # Create timetable
            # ------------------------------------------------

            task = Task.objects.create(
                user=request.user,
                todo_title=title,
                timetable_type="daily",
                week_start=timetable_date,
                week_end=timetable_date,
                completed=False,
                reminder_enabled=reminder_enabled,
                is_deleted=False,
            )

            # ------------------------------------------------
            # Create activities
            # ------------------------------------------------

            TaskItem.objects.bulk_create([
                TaskItem(
                    task=task,
                    description=item["description"],
                    date=item["date"],
                    start_time=item["start_time"],
                    end_time=item["end_time"],
                    completed=False,
                    order=item["order"],
                )
                for item in cleaned_items
            ])

        task = Task.objects.prefetch_related("items").get(
            id=task.id
        )

        return Response(
            TaskSerializer(task).data,
            status=status.HTTP_201_CREATED,
        )

   

    except Exception:
        traceback.print_exc()

        return Response(
            {"error": "Could not create the daily timetable."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )






# ============================================================
# CREATE WEEKLY TIMETABLE
# ============================================================

@api_view(["POST"])
@permission_classes([IsAuthenticated,])
def create_weekly_timetable(request):

    title, title_error = validate_timetable_title(
        request.data.get("title")
    )

    if title_error:
        return Response(
            {"error": title_error},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        week_start = parse_date(
            request.data.get("week_start"),
            "week_start",
        )

    except ValueError as exc:
        return Response(
            {"error": str(exc)},
            status=status.HTTP_400_BAD_REQUEST,
        )
        
        
    reminder_enabled = request.data.get("reminder_enabled", False)

    if not isinstance(reminder_enabled, bool):
        return Response(
            {"error": "reminder_enabled must be true or false."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # --------------------------------------------------------
    # Weekly timetable must begin on Monday
    # --------------------------------------------------------

    if week_start.weekday() != 0:
        return Response(
            {
                "error": (
                    "The weekly timetable must start on Monday."
                )
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Monday + 5 days = Saturday
    week_end = week_start + timedelta(days=5)

    cleaned_items, items_error = validate_timetable_items(
        items=request.data.get("items"),
        timetable_type="weekly",
        week_start=week_start,
        week_end=week_end,
    )

    if items_error:
        return Response(
            {"error": items_error},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        with transaction.atomic():
            
           
          # --------------------------------------------------------
          # Limit active weekly timetables to four per user
          # --------------------------------------------------------

            active_weekly_count = Task.objects.filter(
                user=request.user,
                timetable_type="weekly",
                is_deleted=False,
                completed=False,
            ).count()

            if active_weekly_count >= 4:
                return Response(
                    {
                       "error": (
                       "You can have a maximum of four active weekly "
                       "timetables. Complete or delete an existing "
                       "weekly timetable before creating another."
                       ),
                       "code": "weekly_timetable_limit_reached",
                       "limit": 4,
                       "active_count": active_weekly_count,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )


           
            # ------------------------------------------------
            # Create timetable
            # ------------------------------------------------

            task = Task.objects.create(
                user=request.user,
                todo_title=title,
                timetable_type="weekly",
                week_start=week_start,
                week_end=week_end,
                completed=False,
                reminder_enabled=reminder_enabled,
                is_deleted=False,
            )

            # ------------------------------------------------
            # Create activities
            # ------------------------------------------------

            TaskItem.objects.bulk_create([
                TaskItem(
                    task=task,
                    description=item["description"],
                    date=item["date"],
                    start_time=item["start_time"],
                    end_time=item["end_time"],
                    completed=False,
                    order=item["order"],
                )
                for item in cleaned_items
            ])

        task = Task.objects.prefetch_related("items").get(
            id=task.id
        )

        return Response(
            TaskSerializer(task).data,
            status=status.HTTP_201_CREATED,
        )

    

    except Exception:
        traceback.print_exc()

        return Response(
            {"error": "Could not create the weekly timetable."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )





# ============================================================
# GET BOTH ACTIVE TIMETABLES
# ============================================================


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_active_task(request):
    """
    Return all active daily and weekly timetables for the user.
    """

    tasks = Task.objects.filter(
        user=request.user,
        is_deleted=False,
        completed=False,
    ).prefetch_related("items").order_by("-created_at")

    daily_tasks = tasks.filter(
        timetable_type="daily"
    )

    weekly_tasks = tasks.filter(
        timetable_type="weekly"
    )

    return Response(
        {
            "daily_timetables": TaskSerializer(
                daily_tasks,
                many=True
            ).data,
            "weekly_timetables": TaskSerializer(
                weekly_tasks,
                many=True
            ).data,
            "daily_count": daily_tasks.count(),
            "weekly_count": weekly_tasks.count(),
            "weekly_limit": 4,
        },
        status=status.HTTP_200_OK,
    )

    
    

# ============================================================
# GET SINGLE TIMETABLE
# ============================================================

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def task_detail(request, id):
    try:
        task = Task.objects.prefetch_related("items").get(
            id=id,
            user=request.user,
            is_deleted=False,
        )

        serializer = TaskSerializer(task)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

    except Task.DoesNotExist:
        return Response(
            {"error": "Timetable not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    except Exception:
        traceback.print_exc()

        return Response(
            {"error": "Server error."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
        
        
        
# ============================================================
# GET ALL NON-DELETED TIMETABLES
# ============================================================

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_all_task(request):
    try:
        tasks = (
            Task.objects.filter(
                user=request.user,
                is_deleted=False,
            )
            .prefetch_related("items")
            .order_by("-created_at")
        )

        data = []

        for task in tasks:
            total_items = task.items.count()

            completed_items = task.items.filter(
                completed=True
            ).count()

            data.append({
                "id": task.id,
                "todo_title": task.todo_title,
                "timetable_type": task.timetable_type,
                "week_start": task.week_start,
                "week_end": task.week_end,
                "completed": task.completed,
                "total_items": total_items,
                "completed_items": completed_items,
                "created_at": task.created_at,
            })

        return Response(
            data,
            status=status.HTTP_200_OK,
        )

    except Exception:
        traceback.print_exc()

        return Response(
            {"error": "Server error."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
        
        
        
        
        
# ============================================================
# COMPLETE / UNCOMPLETE TIMETABLE ACTIVITY
# ============================================================




@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def update_task_item(request, task_id, item_id):

    completed = request.data.get("completed")

    if not isinstance(completed, bool):
        return Response(
            {"error": "completed must be either true or false."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        with transaction.atomic():

            # Lock the timetable while updating its completion state.
            task = (
                Task.objects.select_for_update()
                .filter(
                    id=task_id,
                    user=request.user,
                    is_deleted=False,
                )
                .first()
            )

            if task is None:
                return Response(
                    {"error": "Timetable not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            item = TaskItem.objects.filter(
                id=item_id,
                task=task,
            ).first()

            if item is None:
                return Response(
                    {"error": "Activity not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            # ------------------------------------------------
            # Prevent reopening an old timetable when a
            # replacement of the same type already exists.
            # ------------------------------------------------

            if task.completed and not completed:

                replacement_exists = Task.objects.filter(
                    user=request.user,
                    timetable_type=task.timetable_type,
                    is_deleted=False,
                    completed=False,
                ).exclude(
                    id=task.id
                ).exists()

                if replacement_exists:
                    return Response(
                        {
                            "error": (
                                "This timetable has been completed "
                                "and replaced. Its activities can no "
                                "longer be marked incomplete."
                            )
                        },
                        status=status.HTTP_409_CONFLICT,
                    )

            # ------------------------------------------------
            # Update the activity
            # ------------------------------------------------

            item.completed = completed

            item.save(
                update_fields=["completed"]
            )

            # ------------------------------------------------
            # Recalculate timetable completion
            # An empty timetable must remain incomplete.
            # ------------------------------------------------

            has_items = task.items.exists()

            all_items_completed = (
                has_items
                and not task.items.filter(
                    completed=False
                ).exists()
            )

            if all_items_completed:
                task.completed = True

            elif not task.completed:
                task.completed = False

            # If task.completed was already True and reopening
            # was permitted, the checks above ensure there is
            # no active replacement of the same timetable type.
            elif not completed:
                task.completed = False

            task.save(
                update_fields=["completed"]
            )

            return Response(
                {
                    "message": "Activity updated successfully.",
                    "item": TaskItemSerializer(item).data,
                    "task_completed": task.completed,
                },
                status=status.HTTP_200_OK,
            )

    except Exception:
        traceback.print_exc()

        return Response(
            {"error": "Server error."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )






@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def update_timetable(request, id):
    try:
        with transaction.atomic():
            # Lock the timetable while it is being updated.
            task = Task.objects.select_for_update().filter(
                id=id,
                user=request.user,
                is_deleted=False,
            ).first()

            if task is None:
                return Response(
                    {"error": "Timetable not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            if task.completed:
                return Response(
                    {"error": "Completed timetables cannot be edited."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            data = request.data
            
            
        # -----------------------------------------------
        # Validate reminder preference
        # -----------------------------------------------

            new_reminder_enabled = task.reminder_enabled

            if "reminder_enabled" in data:
                reminder_value = data.get("reminder_enabled")

                if not isinstance(reminder_value, bool):
                    return Response(
                        {"error": "reminder_enabled must be true or false."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                new_reminder_enabled = reminder_value

            # -----------------------------------------------
            # 1. Validate the title
            # -----------------------------------------------
            new_title = task.todo_title

            if "title" in data:
                new_title, title_error = validate_timetable_title(
                    data.get("title")
                )

                if title_error:
                    return Response(
                        {"error": title_error},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            # -----------------------------------------------
            # 2. Validate the timetable date range
            # -----------------------------------------------
            new_start = task.week_start
            new_end = task.week_end

            try:
                if task.timetable_type == "daily":
                    if "date" in data:
                        new_start = parse_date(
                            data.get("date"),
                            "date",
                        )

                    new_end = new_start

                elif task.timetable_type == "weekly":
                    if "week_start" in data:
                        new_start = parse_date(
                            data.get("week_start"),
                            "week_start",
                        )

                    if new_start.weekday() != 0:
                        return Response(
                            {
                                "error": (
                                    "The weekly timetable must start "
                                    "on Monday."
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                    new_end = new_start + timedelta(days=5)

            except ValueError as exc:
                return Response(
                    {"error": str(exc)},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # -----------------------------------------------
            # 3. Prepare existing activities
            # -----------------------------------------------
            existing_items = {
                item.id: item
                for item in task.items.all()
            }

            # If the timetable date range changes, shift existing
            # activity dates by the same number of days.
            date_shift = (new_start - task.week_start).days

            planned_items = {}

            for item_id, item in existing_items.items():
                shifted_date = item.date + timedelta(
                    days=date_shift
                )

                planned_items[item_id] = {
                    "instance": item,
                    "description": item.description,
                    "date": shifted_date,
                    "start_time": item.start_time,
                    "end_time": item.end_time,
                    "completed": item.completed,
                    "order": item.order,
                    "is_new": False,
                }

            # -----------------------------------------------
            # 4. Process requested activity additions/edits
            # -----------------------------------------------
            if "items" in data:
                items_data = data.get("items")

                if not isinstance(items_data, list):
                    return Response(
                        {"error": "items must be a list."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                seen_ids = set()

                for index, item_data in enumerate(
                    items_data,
                    start=1,
                ):
                    if not isinstance(item_data, dict):
                        return Response(
                            {
                                "error": (
                                    f"Activity {index} must be an object."
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                    item_id = item_data.get("id")

                    # Existing activity: verify ownership by timetable.
                    if item_id is not None:
                        if item_id in seen_ids:
                            return Response(
                                {
                                    "error": (
                                        "An activity ID cannot appear "
                                        "more than once."
                                    )
                                },
                                status=status.HTTP_400_BAD_REQUEST,
                            )

                        seen_ids.add(item_id)

                        if item_id not in existing_items:
                            return Response(
                                {
                                    "error": (
                                        f"Activity {item_id} does not "
                                        "belong to this timetable."
                                    )
                                },
                                status=status.HTTP_400_BAD_REQUEST,
                            )

                    description = item_data.get("description")

                    if (
                        not isinstance(description, str)
                        or not description.strip()
                    ):
                        return Response(
                            {
                                "error": (
                                    f"Activity {index} requires "
                                    "a description."
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                    try:
                        item_date = parse_date(
                            item_data.get("date"),
                            f"Activity {index} date",
                        )

                        start_time = parse_time(
                            item_data.get("start_time"),
                            f"Activity {index} start_time",
                        )

                        end_time = parse_time(
                            item_data.get("end_time"),
                            f"Activity {index} end_time",
                        )

                    except ValueError as exc:
                        return Response(
                            {"error": str(exc)},
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                    if end_time <= start_time:
                        return Response(
                            {
                                "error": (
                                    f"Activity {index}: end time must "
                                    "be later than start time."
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                    if not new_start <= item_date <= new_end:
                        return Response(
                            {
                                "error": (
                                    f"Activity {index} must fall "
                                    "within the timetable date range."
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                    if task.timetable_type == "daily":
                        if item_date != new_start:
                            return Response(
                                {
                                    "error": (
                                        f"Activity {index} must use "
                                        "the daily timetable date."
                                    )
                                },
                                status=status.HTTP_400_BAD_REQUEST,
                            )

                    if item_id is not None:
                        old = existing_items[item_id]

                        details_changed = (
                            old.description != description.strip()
                            or old.date != item_date
                            or old.start_time != start_time
                            or old.end_time != end_time
                        )

                        planned_items[item_id] = {
                            "instance": old,
                            "description": description.strip(),
                            "date": item_date,
                            "start_time": start_time,
                            "end_time": end_time,
                            "completed": (
                                False if details_changed else old.completed
                            ),
                            "order": old.order,
                            "is_new": False,
                        }

                    else:
                        # New activities receive an order after existing ones.
                        planned_items[f"new_{index}"] = {
                            "instance": None,
                            "description": description.strip(),
                            "date": item_date,
                            "start_time": start_time,
                            "end_time": end_time,
                            "completed": False,
                            "order": max(
                                (
                                    entry["order"]
                                    for entry in planned_items.values()
                                ),
                                default=0,
                            ) + 1,
                            "is_new": True,
                        }
                        
            # -----------------------------------------------
            # 4B. Process activity deletions
            # -----------------------------------------------
            
            deleted_item_ids = data.get("deleted_item_ids", [])
            
            if not isinstance(deleted_item_ids, list):
                return Response(
                    {"error": "deleted_item_ids must be a list."},
                    status=status.HTTP_400_BAD_REQUEST,
                    )
            
            if len(deleted_item_ids) != len(set(deleted_item_ids)):
                return Response(
                    {"error": "An activity cannot be deleted more than once."},
                    status=status.HTTP_400_BAD_REQUEST,
                    )
            
            for item_id in deleted_item_ids:
            
                if not isinstance(item_id, int) or isinstance(item_id, bool):
                    return Response(
                        {
                            "error": "Invalid activity ID."},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
            
                if item_id not in existing_items:
                    return Response(
                        {
                            "error": (
                            f"Activity {item_id} does not "
                            "belong to this timetable."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                        )
            
                if item_id in seen_ids:
                    return Response(
                        {
                            "error": (
                            f"Activity {item_id} cannot be "
                            "edited and deleted at the same time."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                        )
            
                planned_items.pop(item_id, None)
            

            # -----------------------------------------------
            # 5. Validate all existing activities after shifting
            # -----------------------------------------------
            for entry in planned_items.values():
                if not new_start <= entry["date"] <= new_end:
                    return Response(
                        {
                            "error": (
                                "Changing the timetable date range would "
                                "leave an existing activity outside it. "
                                "Supply a valid date for that activity."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                    
                    
            
            # -----------------------------------------------
            # 6. Save timetable fields
            # -----------------------------------------------
            task.todo_title = new_title
            task.week_start = new_start
            task.week_end = new_end
            task.reminder_enabled = new_reminder_enabled

            task.save(
                update_fields=[
                   "todo_title",
                   "week_start",
                   "week_end",
                   "reminder_enabled",
                ]
            )

            # -----------------------------------------------
            # 7. Save activity additions and edits
            # -----------------------------------------------
            for entry in planned_items.values():
            # Delete activities explicitly removed by the user.
                if deleted_item_ids:
                    task.items.filter(
                    id__in=deleted_item_ids
                    ).delete()
                if entry["is_new"]:
                    TaskItem.objects.create(
                        task=task,
                        description=entry["description"],
                        date=entry["date"],
                        start_time=entry["start_time"],
                        end_time=entry["end_time"],
                        completed=False,
                        order=entry["order"],
                    )

                else:
                    item = entry["instance"]

                    details_changed = (
                        item.description != entry["description"]
                        or item.date != entry["date"]
                        or item.start_time != entry["start_time"]
                        or item.end_time != entry["end_time"]
                    )

                    item.description = entry["description"]
                    item.date = entry["date"]
                    item.start_time = entry["start_time"]
                    item.end_time = entry["end_time"]
                    item.completed = (
                        False if details_changed else entry["completed"]
                    )
                    item.order = entry["order"]

                    item.save(
                        update_fields=[
                            "description",
                            "date",
                            "start_time",
                            "end_time",
                            "completed",
                            "order",
                        ]
                    )

            # -----------------------------------------------
            # 8. Recalculate timetable completion
            # -----------------------------------------------
            has_items = task.items.exists()

            all_completed = (
                has_items
                and not task.items.filter(completed=False).exists()
            )

            task.completed = all_completed
            task.save(update_fields=["completed"])

            # Return the updated timetable and all activities.
            task = Task.objects.prefetch_related("items").get(
                id=task.id
            )

            return Response(
                TaskSerializer(task).data,
                status=status.HTTP_200_OK,
            )

    except Exception:
        traceback.print_exc()

        return Response(
            {"error": "Could not update the timetable."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )








# ============================================================
# DELETE TIMETABLE - SOFT DELETE
# ============================================================

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_task(request, id):
    try:
        task = Task.objects.filter(
            id=id,
            user=request.user,
            is_deleted=False,
        ).first()

        if task is None:
            return Response(
                {"error": "Timetable not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        task.is_deleted = True

        task.save(
            update_fields=["is_deleted"]
        )

        return Response(
            {"message": "Timetable deleted successfully."},
            status=status.HTTP_200_OK,
        )

    except Exception:
        traceback.print_exc()

        return Response(
            {"error": "Server error."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )



@api_view(["POST"])
@permission_classes([
    IsAuthenticated,
    HasTestingAccess
])
def generate_lecture(request, id):

    try:

        lecture = Lecture.objects.get(
            id=id,
            user=request.user,
            is_deleted=False
        )

    except Lecture.DoesNotExist:

        return JsonResponse(
            {"error": "Transcript does not exist"},
            status=404
        )

    if not lecture.transcript:

        return JsonResponse(
            {"error": "Transcript is not available"},
            status=400
        )

    try:

        notes = generate_lecture_note(
            lecture.transcript
        )

        if not notes:

            return JsonResponse(
                {"error": "Lecture generation failed"},
                status=500
            )

        lecture.lecture = notes

        lecture.save(
            update_fields=["lecture"]
        )

        return JsonResponse(
            {
                "message": "Lecture generated successfully",
                "id": lecture.id,
                "title": lecture.title,
                "transcript": lecture.transcript,
                "lecture": lecture.lecture,
                "status": lecture.status,
                "created_at": lecture.created_at,
            },
            status=200
        )

    except Exception as e:

        print(
            "❌ Lecture generation error:",
            repr(e)
        )

        traceback.print_exc()

        return JsonResponse(
            {"error": "Lecture generation failed"},
            status=500
        )
        
        
               
        
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_lecture_detail(request, id):
    try:
        lecture = Lecture.objects.get(id=id, user=request.user, is_deleted=False)
        return JsonResponse({
            "id": lecture.id,
            "title": lecture.title,
            "lecture": lecture.lecture,
            "transcript": lecture.transcript,
            "created_at": lecture.created_at
        })
    except Lecture.DoesNotExist:
        return JsonResponse({"error": "Lecture does not exist"}, status=404)
    except Exception:
        traceback.print_exc()
        return JsonResponse({"error": "Server Error"}, status=500)
        
  


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_lectures(request):
    try:
        lectures = Lecture.objects.filter(user=request.user, is_deleted=False).order_by('-id')
        data = [
            {
                "id": lecture.id,
                "title": lecture.title,
                "lecture": lecture.lecture,
                "transcript": lecture.transcript,
                "created_at": lecture.created_at
            }
            for lecture in lectures
        ]
        return JsonResponse(data, safe=False)
    except Exception:
        traceback.print_exc()
        return JsonResponse({'error': 'Server error'}, status=500)




        
        



    

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_lectures(request, id):
    try:
        lectures = Lecture.objects.get(id=id, user=request.user)
        lectures.delete()
        return JsonResponse({"message": "lecture deleted successfully"}, status=200)
    except Lecture.DoesNotExist:
        return JsonResponse({"error": "lecture not found"}, status=404)
    except Exception as e:
        print("Error deleting lecture:", str(e))
        traceback.print_exc()
        return JsonResponse({"error": "Server Error"}, status=500)
        

        
 
    
    
    

    







 

















@api_view(["GET"])
@permission_classes([IsAuthenticated])
def subscription_status(request):
    subscription, _ = Subscription.objects.get_or_create(user=request.user)
    serializer = SubscriptionSerializer(subscription)
    return Response(serializer.data)




@api_view(["POST"])
@permission_classes([IsAuthenticated])
def initialize_payment(request):
    
    if not request.user.email:
        return Response(
        {"detail": "Please add an email address before subscribing."},
        status=400
       )
        
    subscription = request.user.subscription
    
    if (
    subscription.status == "active"
    and subscription.subscription_end
    and subscription.subscription_end > timezone.now()
    ):
     return Response(
        {"detail": "You already have an active subscription."},
        status=400
     )
     
    source = request.data.get("source", "web") 
    
    print("Payment Source:", source)

    
    plan_name = request.data.get("plan")

    if plan_name not in settings.PAYSTACK_PLANS:
        return Response(
            {"detail": "Invalid subscription plan."},
            status=400
        )

    plan = settings.PAYSTACK_PLANS[plan_name]

    try:
        subscription = request.user.subscription
    except Subscription.DoesNotExist:
        subscription = Subscription.objects.create(
            user=request.user
        )

    reference = f"SN-{request.user.id}-{int(timezone.now().timestamp())}"

    amount = plan["amount"] * 100

    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }

    data = {
    "email": request.user.email,
    "amount": amount,
    "reference": reference,
    "plan": plan["code"],
    "metadata": {
        "user_id": request.user.id,
        "plan": plan_name,
    },
    "callback_url": (
    "https://smartnotes.cv/payment/callback"
    if source == "mobile"
    else "https://smartnotesfrontend.onrender.com/payment/callback"
    ),
    }

    try:
        response = requests.post(
            "https://api.paystack.co/transaction/initialize",
            json=data,
            headers=headers,
            timeout=30,
        )

        response_data = response.json()
        
       
       
    except requests.RequestException:
        return Response(
            {"detail": "Unable to connect to Paystack."},
            status=503
        )

    if not response_data.get("status"):
        return Response(
            {
                "detail": response_data.get(
                    "message",
                    "Unable to initialize payment."
                )
            },
            status=400
        )

    subscription.paystack_reference = reference
    subscription.plan = plan_name
    subscription.save(
        update_fields=[
            "paystack_reference",
            "plan",
            "updated_at",
        ]
    )

    return Response(
        {
            "authorization_url": response_data["data"]["authorization_url"],
            "access_code": response_data["data"]["access_code"],
            "reference": reference,
        },
        status=200
    )
    
    

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def verify_payment(request, reference):

    # -----------------------------------
    # Get user's subscription
    # -----------------------------------

    try:
        subscription = request.user.subscription

    except Subscription.DoesNotExist:
        return Response(
            {"detail": "Subscription not found."},
            status=404
        )

    # -----------------------------------
    # Validate payment reference
    # -----------------------------------
    
    
    if subscription.paystack_reference != reference:
        return Response(
            {"detail": "Invalid payment reference."},
            status=400
        )

    # -----------------------------------
    # Paystack headers
    # -----------------------------------

    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }

    # -----------------------------------
    # Verify transaction with Paystack
    # -----------------------------------

    try:

        response = requests.get(
            f"https://api.paystack.co/transaction/verify/{reference}",
            headers=headers,
            timeout=30,
        )

        response_data = response.json()

    except requests.RequestException:

        return Response(
            {
                "detail":
                "Unable to connect to Paystack. "
                "Please try again."
            },
            status=503
        )

    # -----------------------------------
    # Check Paystack response
    # -----------------------------------

    if not response_data.get("status"):

        return Response(
            {
                "detail": response_data.get(
                    "message",
                    "Payment verification failed."
                )
            },
            status=400
        )

    transaction = response_data.get("data", {})

    payment_status = transaction.get("status")

    # -----------------------------------
    # Payment abandoned
    # -----------------------------------

    if payment_status == "abandoned":

        return Response(
            {
                "detail": (
                    "Your payment was cancelled or abandoned. "
                    "Your subscription has not been activated."
                ),
                "status": "abandoned",
            },
            status=400
        )

    # -----------------------------------
    # Payment failed
    # -----------------------------------

    if payment_status == "failed":

        return Response(
            {
                "detail": (
                    "Your payment could not be completed. "
                    "Your subscription has not been activated."
                ),
                "status": "failed",
            },
            status=400
        )

    # -----------------------------------
    # Payment not completed
    # -----------------------------------

    if payment_status != "success":

        return Response(
            {
                "detail": (
                    "Payment has not been completed yet. "
                    "Please try again."
                ),
                "status": payment_status,
            },
            status=400
        )

    # -----------------------------------
    # Successful transaction
    # -----------------------------------

    transaction_id = transaction.get("id")

    if not transaction_id:

        return Response(
            {
                "detail":
                "Paystack transaction ID was not found."
            },
            status=400
        )

    transaction_id = str(transaction_id)

    # -----------------------------------
    # IMPORTANT:
    #
    # Prevent the same payment from being
    # processed more than once.
    # -----------------------------------

    if (
        subscription.paystack_transaction_id
        and
        subscription.paystack_transaction_id == transaction_id
    ):

        

        return Response(
            {
                "message":
                "Payment has already been processed.",
                "plan": subscription.plan,
                "status": subscription.status,
                "subscription_start":
                    subscription.subscription_start,
                "subscription_end":
                    subscription.subscription_end,
                "days_left":
                    subscription.days_left,
                "premium":
                    subscription.premium,
            },
            status=200
        )

    # -----------------------------------
    # Process payment
    # -----------------------------------

    try:

        # --------------------------------
        # FIRST PAYMENT
        # --------------------------------

        if not subscription.paystack_transaction_id:

            

            activate_subscription(
                subscription,
                transaction
            )

            message = (
                "Subscription activated successfully."
            )

        # --------------------------------
        # NEW PAYMENT
        #
        # This branch is mainly for a
        # legitimate new transaction.
        # --------------------------------

        else:

            
            # ----------------------------
            # Don't renew a subscription
            # that has been marked as
            # non-renewing/cancelled.
            # ----------------------------

            if subscription.cancel_at_period_end:

                

                return Response(
                    {
                        "message":
                        "Payment received, but the "
                        "subscription is marked as "
                        "non-renewing."
                    },
                    status=200
                )

            renew_subscription(
                subscription,
                transaction
            )

            message = (
                "Subscription renewed successfully."
            )

    except ValueError as e:

        return Response(
            {"detail": str(e)},
            status=400
        )

    # -----------------------------------
    # Return updated subscription
    # -----------------------------------

    return Response(
        {
            "message": message,
            "plan": subscription.plan,
            "status": subscription.status,
            "subscription_start":
                subscription.subscription_start,
            "subscription_end":
                subscription.subscription_end,
            "days_left":
                subscription.days_left,
            "premium":
                subscription.premium,
        },
        status=200
    )
    
    
    
    
    
    
     

def activate_subscription(subscription, transaction):

    plan = subscription.plan
    now = timezone.now()

    # -----------------------------
    # Determine subscription duration
    # -----------------------------

    if plan == "monthly":
        duration = timedelta(days=30)

    elif plan == "yearly":
        duration = timedelta(days=365)

    else:
        raise ValueError("Invalid subscription plan.")

    # -----------------------------
    # Determine subscription end
    # -----------------------------
    # If the user still has trial time remaining,
    # preserve it and add the purchased subscription
    # duration to the trial end date.
    #
    # Example:
    # Trial ends: August 30
    # Monthly plan: 30 days
    # New end: September 29
    #
    # If the trial has already expired, start the
    # purchased subscription from now.

    if subscription.trial_end and subscription.trial_end > now:

        new_subscription_end = (
            subscription.trial_end + duration
        )

    else:

        new_subscription_end = (
            now + duration
        )

    # -----------------------------
    # First activation
    # -----------------------------

    if (
        subscription.status != "active"
        or not subscription.subscription_end
        or subscription.subscription_end <= now
    ):

        subscription.status = "active"

        # The paid subscription begins when payment
        # is successfully processed.
        subscription.subscription_start = now

        subscription.subscription_end = (
            new_subscription_end
        )

    # -----------------------------
    # Existing active subscription
    # -----------------------------

    else:

        # Do not renew a subscription that has been
        # scheduled for cancellation.
        if subscription.cancel_at_period_end:

            raise ValueError(
                "Subscription is scheduled for cancellation."
            )

        # Existing active subscription:
        # preserve its remaining time and add the
        # newly purchased duration.
        subscription.subscription_end = (
            subscription.subscription_end + duration
        )

    # -----------------------------
    # Paystack transaction
    # -----------------------------

    transaction_id = transaction.get("id")

    if transaction_id:

        subscription.paystack_transaction_id = str(
            transaction_id
        )

    reference = transaction.get("reference")

    if reference:

        subscription.paystack_reference = reference

    # -----------------------------
    # Paystack customer
    # -----------------------------

    customer = transaction.get("customer", {})

    customer_id = customer.get("id")
    customer_code = customer.get("customer_code")

    if customer_code:

        subscription.paystack_customer_code = (
            customer_code
        )

    # -----------------------------
    # Paystack recurring subscription
    # -----------------------------

    if customer_id:

        plan_code = settings.PAYSTACK_PLANS[
            plan
        ]["code"]

        paystack_subscription = (
            get_paystack_subscription(
                customer_id,
                plan_code
            )
        )

        if paystack_subscription:

            subscription.paystack_subscription_code = (
                paystack_subscription.get(
                    "subscription_code",
                    ""
                )
            )

            subscription.paystack_email_token = (
                paystack_subscription.get(
                    "email_token"
                )
            )

    # -----------------------------
    # Save subscription
    # -----------------------------

    subscription.save()

    return subscription




def renew_subscription(subscription, transaction):
    now = timezone.now()

    # ---------------------------------------
    # Prevent duplicate transaction processing
    # ---------------------------------------

    transaction_id = transaction.get("id")

    if not transaction_id:
        raise ValueError(
            "Missing Paystack transaction ID."
        )

    transaction_id = str(transaction_id)

    if (
        subscription.paystack_transaction_id
        == transaction_id
    ):
        
        return subscription

    # ---------------------------------------
    # Determine renewal duration
    # ---------------------------------------

    if subscription.plan == "monthly":
        duration = timedelta(days=30)

    elif subscription.plan == "yearly":
        duration = timedelta(days=365)

    else:
        raise ValueError(
            "Invalid subscription plan."
        )

    # ---------------------------------------
    # Extend existing subscription
    # ---------------------------------------

    if (
        subscription.subscription_end
        and subscription.subscription_end > now
    ):
        subscription.subscription_end += duration

    else:
        subscription.subscription_end = now + duration

    subscription.status = "active"

    # ---------------------------------------
    # Save Paystack transaction
    # ---------------------------------------

    subscription.paystack_transaction_id = (
        transaction_id
    )

    subscription.save(
        update_fields=[
            "status",
            "subscription_end",
            "paystack_transaction_id",
            "updated_at",
        ]
    )

    
    return subscription



def get_paystack_subscription(customer_id, plan_code):

    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }

    try:
        response = requests.get(
            "https://api.paystack.co/subscription",
            params={
                "customer": customer_id
            },
            headers=headers,
            timeout=30,
        )

        response_data = response.json()

    except requests.RequestException:
        return None

    if not response_data.get("status"):
        return None

    subscriptions = response_data.get("data", [])

    for item in subscriptions:

        if item.get("plan", {}).get(
            "plan_code"
        ) == plan_code:

            return item

    return None


@api_view(["POST"])
def paystack_webhook(request):

   

    # ---------------------------------------
    # Verify Paystack signature
    # ---------------------------------------

    signature = request.headers.get(
        "x-paystack-signature"
    )

    if not signature:
        return Response(
            {"detail": "Missing Paystack signature."},
            status=400
        )

    secret_key = settings.PAYSTACK_SECRET_KEY

    computed_signature = hmac.new(
        secret_key.encode("utf-8"),
        request.body,
        hashlib.sha512
    ).hexdigest()

    if not hmac.compare_digest(
        computed_signature,
        signature
    ):
        return Response(
            {"detail": "Invalid signature."},
            status=400
        )

    event = request.data
    event_type = event.get("event")
    
   

    # ---------------------------------------
    # Failed payment
    # ---------------------------------------

    if event_type in [
        "charge.failed",
        "invoice.payment_failed",
    ]:

        print("PAYMENT FAILED")
        print(
            "FAILED PAYMENT DATA:",
            event.get("data", {})
        )

        return Response(
            {
                "message":
                    "Payment failed. Subscription was not renewed."
            },
            status=200
        )

    # ---------------------------------------
    # Subscription no longer renewing
    # ---------------------------------------

    if event_type == "subscription.not_renew":

        subscription_data = event.get("data", {})

        subscription_code = subscription_data.get(
            "subscription_code"
        )

        if not subscription_code:
            return Response(
                {
                    "message":
                        "Missing subscription code."
                },
                status=200
            )

        subscription = (
            Subscription.objects
            .filter(
                paystack_subscription_code=subscription_code
            )
            .first()
        )

        if subscription:

            subscription.cancel_at_period_end = True

            if not subscription.cancelled_at:
                subscription.cancelled_at = timezone.now()

            subscription.save(
                update_fields=[
                    "cancel_at_period_end",
                    "cancelled_at",
                    "updated_at",
                ]
            )

        return Response(
            {
                "message":
                    "Subscription marked as non-renewing."
            },
            status=200
        )

    # ---------------------------------------
    # Subscription disabled
    # ---------------------------------------

    if event_type == "subscription.disable":

        subscription_data = event.get("data", {})

        subscription_code = subscription_data.get(
            "subscription_code"
        )

        if not subscription_code:
            return Response(
                {
                    "message":
                        "Missing subscription code."
                },
                status=200
            )

        subscription = (
            Subscription.objects
            .filter(
                paystack_subscription_code=subscription_code
            )
            .first()
        )

        if subscription:

            subscription.cancel_at_period_end = True

            if not subscription.cancelled_at:
                subscription.cancelled_at = timezone.now()

            subscription.save(
                update_fields=[
                    "cancel_at_period_end",
                    "cancelled_at",
                    "updated_at",
                ]
            )

        return Response(
            {
                "message":
                    "Subscription marked as disabled."
            },
            status=200
        )

    # ---------------------------------------
    # Ignore other events
    # ---------------------------------------

    if event_type != "charge.success":

        return Response(
            {
                "message":
                    "Event ignored."
            },
            status=200
        )

    # ---------------------------------------
    # Successful payment
    # ---------------------------------------

    transaction = event.get("data", {})

    reference = transaction.get("reference")

    if not reference:

        return Response(
            {
                "detail":
                    "Missing transaction reference."
            },
            status=400
        )

    # ---------------------------------------
    # Find subscription by reference
    # ---------------------------------------

    subscription = None

    try:

        subscription = Subscription.objects.get(
            paystack_reference=reference
        )

    except Subscription.DoesNotExist:

        pass

    # ---------------------------------------
    # Fallback: find by Paystack customer code
    # ---------------------------------------

    if subscription is None:

        customer = transaction.get(
            "customer",
            {}
        )

        customer_code = customer.get(
            "customer_code"
        )

        if customer_code:

            subscription = (
                Subscription.objects
                .filter(
                    paystack_customer_code=customer_code
                )
                .first()
            )

    # ---------------------------------------
    # Subscription could not be identified
    # ---------------------------------------

    if subscription is None:

        return Response(
            {
                "detail":
                    "Unable to identify the SmartNotes subscription."
            },
            status=404
        )

    # ---------------------------------------
    # Process successful payment
    # ---------------------------------------

    try:

        # -----------------------------------
        # First payment
        # -----------------------------------

        if not subscription.paystack_subscription_code:

            activate_subscription(
                subscription,
                transaction
            )

            message = (
                "Subscription activated successfully."
            )

        # -----------------------------------
        # Recurring payment
        # -----------------------------------

        else:

            renew_subscription(
                subscription,
                transaction
            )

            message = (
                "Subscription renewed successfully."
            )

    except ValueError as e:

        return Response(
            {
                "detail": str(e)
            },
            status=400
        )

    # ---------------------------------------
    # Success
    # ---------------------------------------

    return Response(
        {
            "message": message,
        },
        status=200
    )



def disable_paystack_subscription(subscription):

    if not subscription.paystack_subscription_code:
        return False, "No Paystack subscription found."

    if not subscription.paystack_email_token:
        return False, "Missing Paystack subscription verification token."

    headers = {
        "Authorization":
            f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }

    data = {
        "code": subscription.paystack_subscription_code,
        "token": subscription.paystack_email_token,
    }

    try:

        response = requests.post(
            "https://api.paystack.co/subscription/disable",
            json=data,
            headers=headers,
            timeout=30,
        )

        response_data = response.json()

    except requests.RequestException:

        return False, "Unable to contact Paystack."

    if not response_data.get("status"):

        return False, response_data.get(
            "message",
            "Unable to cancel the Paystack subscription."
        )

    return True, None


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def cancel_subscription(request):

    subscription = request.user.subscription

    # Make sure the user actually has an active subscription
    if not subscription.is_active:
        return Response(
            {
                "detail": "You do not have an active subscription."
            },
            status=400
        )

    # Prevent cancelling twice
    if subscription.cancel_at_period_end:
        return Response(
            {
                "detail":
                "Your subscription is already scheduled for cancellation."
            },
            status=400
        )

    # Make sure Paystack information exists
    if not subscription.paystack_subscription_code:
        return Response(
            {
                "detail":
                "We could not find your Paystack subscription."
            },
            status=400
        )

    if not subscription.paystack_email_token:
        return Response(
            {
                "detail":
                "We could not verify your Paystack subscription."
            },
            status=400
        )

    success, error_message = disable_paystack_subscription(
        subscription
    )

    if not success:

        if error_message == "Unable to contact Paystack.":

            return Response(
                {
                    "detail": error_message
                },
                status=503
            )

        return Response(
            {
                "detail": error_message
            },
            status=400
        )

    # --------------------------------
    # Paystack cancellation succeeded
    # --------------------------------

    subscription.cancel_at_period_end = True
    subscription.cancelled_at = timezone.now()

    subscription.save(
        update_fields=[
            "cancel_at_period_end",
            "cancelled_at",
            "updated_at",
        ]
    )

    return Response(
        {
            "message":
                "Your subscription has been cancelled. "
                "You will continue to have premium access "
                "until the end of your current billing period.",

            "status": subscription.status,

            "cancelled_at":
                subscription.cancelled_at,

            "subscription_end":
                subscription.subscription_end,

            "cancel_at_period_end":
                subscription.cancel_at_period_end,
        },
        status=200
    )
    
    
    
    
    
    
    
    
@api_view(["POST"])
@permission_classes([IsAuthenticated, HasTestingAccess])
def generate_quiz_view(request):

    try:
        # -----------------------------------
        # Get request data
        # -----------------------------------

        lecture_id = request.data.get("lecture_id")
        tutorial_id = request.data.get("tutorial_id")

        difficulty = request.data.get("difficulty")
        question_type = request.data.get("question_type")

        
        # -----------------------------------
        # Validate source
        # -----------------------------------

        if not lecture_id and not tutorial_id:
            return Response(
                {
                    "error": "Please provide either lecture_id or tutorial_id."
                },
                status=400
            )

        if lecture_id and tutorial_id:
            return Response(
                {
                    "error": "Provide either lecture_id or tutorial_id, not both."
                },
                status=400
            )

        # -----------------------------------
        # Validate difficulty
        # -----------------------------------

        valid_difficulties = {
            "easy": 5,
            "mixed": 10,
            "hard": 20,
        }

        if difficulty not in valid_difficulties:
            return Response(
                {
                    "error": "Invalid difficulty. Choose easy, mixed, or hard."
                },
                status=400
            )

        # -----------------------------------
        # Validate question type
        # -----------------------------------

        valid_question_types = {
            "multiple_choice",
            "true_false",
        }

        if question_type not in valid_question_types:
            return Response(
                {
                    "error": (
                        "Invalid question type. "
                        "Choose multiple_choice or true_false."
                    )
                },
                status=400
            )

        # -----------------------------------
        # Get source content
        # -----------------------------------

        lecture = None
        tutorial = None

        if lecture_id:

            try:
                lecture = Lecture.objects.get(
                    id=lecture_id,
                    user=request.user,
                    is_deleted=False
                )

            except Lecture.DoesNotExist:
                return Response(
                    {
                        "error": "Lecture not found."
                    },
                    status=404
                )

            source_text = lecture.lecture

            if not source_text or not source_text.strip():
                return Response(
                    {
                        "error": "This lecture does not contain any content."
                    },
                    status=400
                )

        else:

            try:
                tutorial = Tutorial.objects.get(
                    id=tutorial_id,
                    user=request.user,
                    is_deleted=False
                )

            except Tutorial.DoesNotExist:
                return Response(
                    {
                        "error": "Tutorial not found."
                    },
                    status=404
                )

            source_text = tutorial.youtube_text

            if not source_text or not source_text.strip():
                return Response(
                    {
                        "error": "This tutorial does not contain any content."
                    },
                    status=400
                )

        # -----------------------------------
        # Generate quiz with AI
        # -----------------------------------

        # print("🧠 Starting quiz generation...")

        quiz_data = generate_quiz(
            source_text=source_text,
            difficulty=difficulty,
            question_type=question_type,
        )

        if not quiz_data:
            return Response(
                {
                    "error": "Unable to generate quiz. Please try again."
                },
                status=500
            )
            
            
       
        # -----------------------------------
        # Save quiz
        # -----------------------------------

        quiz = save_generated_quiz(
            user=request.user,
            difficulty=difficulty,
            question_type=question_type,
            quiz_data=quiz_data,
            lecture=lecture,
            tutorial=tutorial,
        )

        if not quiz:
            return Response(
                {
                    "error": "Quiz was generated but could not be saved."
                },
                status=500
            )
            
            
        # -----------------------------------
        # Deduct one quiz credit
        # -----------------------------------
        
        usage_key = f"quiz:{quiz.id}:usage"
        
        try:
            consume_credit(
                user=request.user,
                feature="quiz",
                idempotency_key=usage_key,
            )
        
        except InsufficientCredits:
            # Do not keep a quiz that the user could not pay for.
            quiz.delete()
        
            balance = get_or_create_credit_balance(request.user)
        
            return Response(
                {
                    "error": (
                        "You have no quiz credits remaining. "
                            "Please purchase a package to continue."
                            ),
                            "code": "insufficient_quiz_credits",
                            "quiz_credits": balance.quiz_credits,
                        },
                        status=402
                    )
        

        # -----------------------------------
        # Prepare questions for frontend
        # -----------------------------------

        questions = quiz.questions.all().order_by("order")

        question_data = []

        for question in questions:

            options = {
                "A": question.option_a,
                "B": question.option_b,
            }

            if question.option_c:
                options["C"] = question.option_c

            if question.option_d:
                options["D"] = question.option_d

            question_data.append(
                {
                    "id": question.id,
                    "order": question.order,
                    "question": question.question,
                    "options": options,
                }
            )

        # -----------------------------------
        # Return quiz
        # -----------------------------------

        return Response(
            {
                "id": quiz.id,
                "difficulty": quiz.difficulty,
                "question_type": quiz.question_type,
                "number_of_questions": quiz.number_of_questions,
                "completed": quiz.completed,
                "questions": question_data,
            },
            status=201
        )

    except Exception as e:

        print("❌ QUIZ GENERATION ERROR:", repr(e))
        traceback.print_exc()

        return Response(
            {
                "error": "An unexpected error occurred while generating the quiz."
            },
            status=500
        )
        
        
        
        
        
@api_view(["POST"])
@permission_classes([IsAuthenticated, HasTestingAccess])
def submit_quiz_view(request, quiz_id):
    try:
        with transaction.atomic():

            try:
                quiz = (
                    Quiz.objects
                    .select_for_update()
                    .get(
                        id=quiz_id,
                        user=request.user
                    )
                )
            except Quiz.DoesNotExist:
                return Response(
                    {"error": "Quiz not found."},
                    status=404
                )

            # Prevent submitting the same quiz twice
            if quiz.completed:
                return Response(
                    {"error": "This quiz has already been completed."},
                    status=400
                )

            answers = request.data.get("answers")

            if not answers:
                return Response(
                    {"error": "Please provide your answers."},
                    status=400
                )

            if not isinstance(answers, dict):
                return Response(
                    {"error": "Answers must be provided as an object."},
                    status=400
                )

            questions = quiz.questions.all().order_by("order")

            if not questions.exists():
                return Response(
                    {"error": "This quiz has no questions."},
                    status=400
                )

            question_list = list(questions)

            # IDs of questions that actually belong to this quiz
            expected_question_ids = {
                str(question.id)
                for question in question_list
            }

            # IDs submitted by the mobile app
            submitted_question_ids = {
                str(question_id)
                for question_id in answers.keys()
            }

            # Make sure every question has an answer
            missing_question_ids = (
                expected_question_ids - submitted_question_ids
            )

            if missing_question_ids:
                return Response(
                    {
                        "error": "Please answer all questions before submitting."
                    },
                    status=400
                )

            # Make sure the request does not contain unrelated questions
            unexpected_question_ids = (
                submitted_question_ids - expected_question_ids
            )

            if unexpected_question_ids:
                return Response(
                    {
                        "error": "Invalid question IDs were submitted."
                    },
                    status=400
                )

            score = 0
            results = []

            # Determine valid answer choices
            if quiz.question_type == "true_false":
                valid_answers = {"A", "B"}
            else:
                valid_answers = {"A", "B", "C", "D"}

            for question in question_list:

                question_id = str(question.id)

                selected_answer = answers.get(question_id)

                if selected_answer is None:
                    return Response(
                        {
                            "error": "Please answer all questions before submitting."
                        },
                        status=400
                    )

                selected_answer = str(
                    selected_answer
                ).strip().upper()

                # Validate the submitted answer choice
                if selected_answer not in valid_answers:
                    return Response(
                        {
                            "error": (
                                f"Invalid answer choice for question "
                                f"{question.id}."
                            )
                        },
                        status=400
                    )

                correct_answer = str(
                    question.correct_answer
                ).strip().upper()

                is_correct = (
                    selected_answer == correct_answer
                )

                if is_correct:
                    score += 1

                QuizAnswer.objects.create(
                    quiz=quiz,
                    question=question,
                    selected_answer=selected_answer,
                    is_correct=is_correct
                )

                results.append({
                    "question_id": question.id,
                    "order": question.order,
                    "selected_answer": selected_answer,
                    "correct_answer": correct_answer,
                    "is_correct": is_correct,
                })

            total_questions = len(question_list)

            percentage = round(
                (score / total_questions) * 100
            )

            quiz.score = score
            quiz.completed = True
            quiz.completed_at = timezone.now()

            quiz.save(
                update_fields=[
                    "score",
                    "completed",
                    "completed_at"
                ]
            )

            return Response(
                {
                    "quiz_id": quiz.id,
                    "score": score,
                    "total_questions": total_questions,
                    "percentage": percentage,
                    "completed": quiz.completed,
                    "completed_at": quiz.completed_at,
                    "results": results,
                },
                status=200
            )

    except Exception:
        traceback.print_exc()

        return Response(
            {
                "error": "An unexpected error occurred while submitting the quiz."
            },
            status=500
        )    
        
        
        
        
        
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def review_quiz_view(request, quiz_id):

    try:
        # -----------------------------------
        # Get quiz
        # -----------------------------------

        try:
            quiz = (
                Quiz.objects
                .prefetch_related("answers")
                .get(
                    id=quiz_id,
                    user=request.user
                )
            )

        except Quiz.DoesNotExist:
            return Response(
                {
                    "error": "Quiz not found."
                },
                status=404
            )

        # -----------------------------------
        # Make sure quiz is completed
        # -----------------------------------

        if not quiz.completed:
            return Response(
                {
                    "error": "This quiz has not been completed yet."
                },
                status=400
            )

        # -----------------------------------
        # Get questions
        # -----------------------------------

        questions = quiz.questions.all().order_by("order")

        # -----------------------------------
        # Get saved answers
        # -----------------------------------

        answers = {
            answer.question_id: answer
            for answer in quiz.answers.all()
        }

        # -----------------------------------
        # Prepare review
        # -----------------------------------

        review_data = []

        for question in questions:

            answer = answers.get(question.id)

            # -----------------------------------
            # Get selected answer
            # -----------------------------------

            selected_answer = ""

            if answer and answer.selected_answer:
                selected_answer = (
                    str(answer.selected_answer)
                    .strip()
                    .upper()
                )

            # -----------------------------------
            # Normalize correct answer
            # -----------------------------------

            correct_answer = (
                str(question.correct_answer)
                .strip()
                .upper()
            )

            # -----------------------------------
            # Build options
            # -----------------------------------

            options = {
                "A": question.option_a,
                "B": question.option_b,
            }

            if question.option_c:
                options["C"] = question.option_c

            if question.option_d:
                options["D"] = question.option_d

            # -----------------------------------
            # Get selected/correct option text
            # -----------------------------------

            selected_answer_text = options.get(
                selected_answer,
                ""
            )

            correct_answer_text = options.get(
                correct_answer,
                ""
            )

            # -----------------------------------
            # Add question review
            # -----------------------------------

            review_data.append(
                {
                    "question_id": question.id,
                    "order": question.order,
                    "question": question.question,

                    "options": options,

                    "selected_answer": selected_answer,
                    "selected_answer_text": selected_answer_text,

                    "correct_answer": correct_answer,
                    "correct_answer_text": correct_answer_text,

                    "explanation": question.explanation or "",

                    "is_correct": (
                        answer.is_correct
                        if answer
                        else False
                    ),
                }
            )

        # -----------------------------------
        # Calculate percentage
        # -----------------------------------

        percentage = 0

        if quiz.number_of_questions:
            percentage = round(
                (
                    quiz.score
                    / quiz.number_of_questions
                ) * 100
            )

        # -----------------------------------
        # Return review
        # -----------------------------------

        return Response(
            {
                "quiz_id": quiz.id,
                "difficulty": quiz.difficulty,
                "question_type": quiz.question_type,
                "score": quiz.score,
                "total_questions": quiz.number_of_questions,
                "percentage": percentage,
                "completed": quiz.completed,
                "completed_at": quiz.completed_at,
                "questions": review_data,
            },
            status=200
        )

    except Exception as e:

        print(
            "❌ QUIZ REVIEW ERROR:",
            repr(e)
        )
        traceback.print_exc()

        return Response(
            {
                "error": (
                    "An unexpected error occurred "
                    "while loading the quiz review."
                )
            },
            status=500
        )
        
        
        
        
        
        
        
        
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def saved_quizzes_view(request):

    try:
        # -----------------------------------
        # Get user's quizzes
        # -----------------------------------

        quizzes = (
            Quiz.objects
            .filter(user=request.user)
            .select_related("lecture", "tutorial")
            .order_by("-created_at")
        )

        # -----------------------------------
        # Prepare quiz list
        # -----------------------------------

        quiz_data = []

        for quiz in quizzes:

            # -------------------------------
            # Determine quiz source
            # -------------------------------

            source_type = None
            source_id = None
            source_title = None

            if quiz.lecture:
                source_type = "lecture"
                source_id = quiz.lecture.id

                source_title = (
                    re.sub(
                        r"[*#_`]",
                        "",
                        quiz.lecture.lecture
                    ).strip()[:80]
                    if quiz.lecture.lecture
                    else "Lecture"
                )

            elif quiz.tutorial:
                source_type = "tutorial"
                source_id = quiz.tutorial.id

                source_title = (
                    quiz.tutorial.youtube_title
                    if quiz.tutorial.youtube_title
                    else "Tutorial"
                )

            # -------------------------------
            # Calculate percentage
            # -------------------------------

            percentage = 0

            if quiz.number_of_questions:
                percentage = round(
                    (
                        quiz.score
                        / quiz.number_of_questions
                    ) * 100
                )

            # -------------------------------
            # Add quiz
            # -------------------------------

            quiz_data.append(
                {
                    "id": quiz.id,
                    "source_type": source_type,
                    "source_id": source_id,
                    "source_title": source_title,
                    "difficulty": quiz.difficulty,
                    "question_type": quiz.question_type,
                    "number_of_questions": quiz.number_of_questions,
                    "score": quiz.score,
                    "percentage": percentage,
                    "completed": quiz.completed,
                    "created_at": quiz.created_at,
                    "completed_at": quiz.completed_at,
                }
            )

        # -----------------------------------
        # Return saved quizzes
        # -----------------------------------

        return Response(
            {
                "count": len(quiz_data),
                "quizzes": quiz_data,
            },
            status=200
        )

    except Exception as e:

        print(
            "❌ SAVED QUIZZES ERROR:",
            repr(e)
        )
        traceback.print_exc()

        return Response(
            {
                "error": (
                    "An unexpected error occurred "
                    "while loading saved quizzes."
                )
            },
            status=500
        )
        
        
        
        
        
        
        
        
@api_view(["POST"])
@permission_classes([IsAuthenticated, HasTestingAccess])
def retake_quiz_view(request, quiz_id):

    try:

        # -----------------------------------
        # Get original quiz
        # -----------------------------------

        try:

            original_quiz = Quiz.objects.get(
                id=quiz_id,
                user=request.user
            )

        except Quiz.DoesNotExist:

            return Response(
                {
                    "error": "Quiz not found."
                },
                status=404
            )


        # -----------------------------------
        # Make sure quiz has a source
        # -----------------------------------

        if not original_quiz.lecture and not original_quiz.tutorial:

            return Response(
                {
                    "error": "This quiz has no valid source."
                },
                status=400
            )


        # -----------------------------------
        # Get original source content
        # -----------------------------------

        lecture = None
        tutorial = None

        if original_quiz.lecture:

            lecture = original_quiz.lecture

            if lecture.is_deleted:

                return Response(
                    {
                        "error": "The lecture used for this quiz has been deleted."
                    },
                    status=400
                )

            source_text = lecture.lecture

            source_type = "lecture"
            source_id = lecture.id


        else:

            tutorial = original_quiz.tutorial

            if tutorial.is_deleted:

                return Response(
                    {
                        "error": "The tutorial used for this quiz has been deleted."
                    },
                    status=400
                )

            source_text = tutorial.youtube_text

            source_type = "tutorial"
            source_id = tutorial.id


        # -----------------------------------
        # Validate source content
        # -----------------------------------

        if not source_text or not source_text.strip():

            return Response(
                {
                    "error": "The original source does not contain any content."
                },
                status=400
            )


        # -----------------------------------
        # Get original quiz settings
        # -----------------------------------

        difficulty = original_quiz.difficulty

        question_type = original_quiz.question_type


        print("===================================")
        print("QUIZ RETAKE REQUEST")
        print("User:", request.user)
        print("Original Quiz ID:", original_quiz.id)
        print("Source Type:", source_type)
        print("Source ID:", source_id)
        print("Difficulty:", difficulty)
        print("Question Type:", question_type)
        print("===================================")


        # -----------------------------------
        # Generate NEW quiz
        # -----------------------------------

        print("🧠 Generating new retake quiz...")


        quiz_data = generate_quiz(
            source_text=source_text,
            difficulty=difficulty,
            question_type=question_type,
        )


        if not quiz_data:

            return Response(
                {
                    "error": "Unable to generate a new quiz. Please try again."
                },
                status=500
            )


        # -----------------------------------
        # Save NEW quiz
        # -----------------------------------

        new_quiz = save_generated_quiz(
            user=request.user,
            difficulty=difficulty,
            question_type=question_type,
            quiz_data=quiz_data,
            lecture=lecture,
            tutorial=tutorial,
        )


        if not new_quiz:

            return Response(
                {
                    "error": "Quiz was generated but could not be saved."
                },
                status=500
            )


        print(
            "✅ Quiz saved successfully. Quiz ID:",
            new_quiz.id
        )


        # -----------------------------------
        # Prepare questions
        # -----------------------------------

        questions = (
            new_quiz.questions
            .all()
            .order_by("order")
        )


        question_data = []


        for question in questions:

            options = {
                "A": question.option_a,
                "B": question.option_b,
            }


            if question.option_c:

                options["C"] = question.option_c


            if question.option_d:

                options["D"] = question.option_d


            question_data.append(
                {
                    "id": question.id,
                    "order": question.order,
                    "question": question.question,
                    "options": options,
                }
            )


        # -----------------------------------
        # Return new quiz
        # -----------------------------------

        return Response(
            {
                "id": new_quiz.id,

                "source_type": source_type,

                "source_id": source_id,

                "difficulty": new_quiz.difficulty,

                "question_type": new_quiz.question_type,

                "number_of_questions": new_quiz.number_of_questions,

                "completed": new_quiz.completed,

                "questions": question_data,
            },
            status=201
        )


    except Exception as e:

        print(
            "❌ QUIZ RETAKE ERROR:",
            repr(e)
        )

        traceback.print_exc()


        return Response(
            {
                "error": (
                    "An unexpected error occurred "
                    "while retaking the quiz."
                )
            },
            status=500
        )