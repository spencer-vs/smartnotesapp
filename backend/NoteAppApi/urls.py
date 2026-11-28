from django.urls import path
from . import views
from .views import NoteListCreate, NoteDeleteView, NoteUpdateView, NoteDetailView,  search_notes, ContactListCreate, get_all_lectures, get_lecture_detail, generate_lecture,  search_lectures, search_tasks, delete_lectures,   send_reset_email, reset_password, test_email, request_password_reset, search_tutorials, subscription_status, initialize_payment, verify_payment, paystack_webhook, cancel_subscription, generate_quiz_view, submit_quiz_view, review_quiz_view, saved_quizzes_view, retake_quiz_view, credit_balance_view, package_purchase_history_view,credit_transaction_history_view, create_daily_timetable, create_weekly_timetable, task_detail, get_all_task, update_task_item, delete_task, get_active_task, update_timetable
from .audio import (
    upload_audio,
    lecture_status,
)

from .tutorials import (
    generate_transcript,
    generate_tutorial_notes,
    get_tutorial_details,
    get_all_tutorials,
    delete_tutorial,
)

urlpatterns = [
   path("notes/", NoteListCreate.as_view(), name="note_list_create"),
   path("notes/<int:pk>/delete/", NoteDeleteView.as_view(), name="delete_note"),
   path("notes/<int:pk>/update/", NoteUpdateView.as_view(), name="update_note"),
   path("notes/<int:pk>/", NoteDetailView.as_view(), name="note-detail"),
   path("notes/search/", search_notes),
   path("notes/search_lectures/", search_lectures),
   path("notes/search_tasks/", search_tasks),
   path("notes/search_tutorials/", search_tutorials),
   path("notes/contact/", ContactListCreate.as_view(), name="contact_us"),
   path("tasks/daily/create/", views.create_daily_timetable, name='create_daily_task'),
   path("tasks/weekly/create/", views.create_weekly_timetable, name='create_weekly_task'),
   path('notes/tasks/<int:id>/', views.task_detail, name='task_detail'),
   path('notes/tasks/active/', views.get_active_task, name="get_active_task"),
   path('notes/tasks/', views.get_all_task, name='get_all_task'),
   path('notes/tasks/<int:task_id>/items/<int:item_id>/', views.update_task_item, name='update_task_item'),
   path('notes/tasks/<int:id>/delete/', views.delete_task, name='delete_task'),
   path("tasks/<int:id>/update/", views.update_timetable, name="update_timetable",),
   path('notes/upload-audio/', upload_audio),
   path("notes/lectures/<int:id>/generate/", generate_lecture, name="generate-lecture",),
   path("notes/lectures/", get_all_lectures, name="get_all_lectures"),
   path("notes/lectures/<int:id>/", get_lecture_detail, name="lecture-detail"),
   path("notes/lectures/<int:id>/status/", lecture_status),
   path("notes/lectures/<int:id>/delete/", delete_lectures, name="delete_lectures"),
   path("notes/generate_transcript/", generate_transcript, name="generate_transcript"),
   path("notes/tutorial/<int:id>/generate_tutorials/", generate_tutorial_notes, name="generate_tutorial_notes",),
   path("notes/quizzes/generate/", generate_quiz_view, name="generate_quiz"),
   path("notes/tutorial/<int:id>/", get_tutorial_details, name="get_tutorial_details",),
   path("notes/tutorials/", get_all_tutorials, name="get_all_tutorials"),
   path("notes/tutorial/<int:id>/delete/",delete_tutorial,name="delete_tutorial",),
   path("notes/quizzes/<int:quiz_id>/submit/", submit_quiz_view, name="submit_quiz"),
   path("notes/quizzes/<int:quiz_id>/review/", review_quiz_view, name="review_quiz"),
   path("notes/quizzes/", saved_quizzes_view, name="saved_quizzes"),
   path("notes/quizzes/<int:quiz_id>/retake/", retake_quiz_view, name="retake_quiz"),
   path("auth/forgot-password/", request_password_reset),
   path("auth/reset-password/<uidb64>/<token>/", reset_password),
   path("test-email/", test_email, name="test_email"),
#    path("subscription/", views.subscription_status),
#    path("subscription/cancel/", cancel_subscription, name="cancel-subscription"),
   path("payment/initialize_payment/", initialize_payment, name="initialize-payment"),
   path("payment/verify/<str:reference>/", verify_payment, name='verify-payment'),
   path("payment/paystack_webhook/", paystack_webhook, name="paystack-webhook"),
   path("credits/balance/", credit_balance_view,name="credit-balance",),
   path("credits/purchases/", package_purchase_history_view, name="package-purchase-history",),
   path("credits/transactions/", credit_transaction_history_view, name="credit-transaction-history",),
  
   
   
]



# create_task, generate_task_schedule, validate_task_schedule, task_detail, get_all_task, update_task_item, delete_task, get_active_task,   

