# # from django.db.models.signals import post_save
# # from django.dispatch import receiver
# # from django.contrib.auth import get_user_model

# # from .models import Subscription

# # User = get_user_model()


# # @receiver(post_save, sender=User)
# # def create_user_subscription(sender, instance, created, **kwargs):
# #     if created:
# #         Subscription.objects.get_or_create(user=instance)
# #         print("Subscription created:", created)







# @api_view(["GET"])
# @permission_classes([IsAuthenticated])
# def subscription_status(request):
#     subscription, _ = Subscription.objects.get_or_create(user=request.user)
#     serializer = SubscriptionSerializer(subscription)
#     return Response(serializer.data)




# @api_view(["POST"])
# @permission_classes([IsAuthenticated])
# def initialize_payment(request):
    
#     if not request.user.email:
#         return Response(
#         {"detail": "Please add an email address before subscribing."},
#         status=400
#        )
        
#     subscription = request.user.subscription
    
#     if (
#     subscription.status == "active"
#     and subscription.subscription_end
#     and subscription.subscription_end > timezone.now()
#     ):
#      return Response(
#         {"detail": "You already have an active subscription."},
#         status=400
#      )
     
#     source = request.data.get("source", "web") 
    
#     print("Payment Source:", source)

    
#     plan_name = request.data.get("plan")

#     if plan_name not in settings.PAYSTACK_PLANS:
#         return Response(
#             {"detail": "Invalid subscription plan."},
#             status=400
#         )

#     plan = settings.PAYSTACK_PLANS[plan_name]

#     try:
#         subscription = request.user.subscription
#     except Subscription.DoesNotExist:
#         subscription = Subscription.objects.create(
#             user=request.user
#         )

#     reference = f"SN-{request.user.id}-{int(timezone.now().timestamp())}"

#     amount = plan["amount"] * 100

#     headers = {
#         "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
#         "Content-Type": "application/json",
#     }

#     data = {
#     "email": request.user.email,
#     "amount": amount,
#     "reference": reference,
#     "plan": plan["code"],
#     "metadata": {
#         "user_id": request.user.id,
#         "plan": plan_name,
#     },
#     "callback_url": (
#     "https://smartnotes.cv/payment/callback"
#     if source == "mobile"
#     else "https://smartnotesfrontend.onrender.com/payment/callback"
#     ),
#     }

#     try:
#         response = requests.post(
#             "https://api.paystack.co/transaction/initialize",
#             json=data,
#             headers=headers,
#             timeout=30,
#         )

#         response_data = response.json()
        
       
       
#     except requests.RequestException:
#         return Response(
#             {"detail": "Unable to connect to Paystack."},
#             status=503
#         )

#     if not response_data.get("status"):
#         return Response(
#             {
#                 "detail": response_data.get(
#                     "message",
#                     "Unable to initialize payment."
#                 )
#             },
#             status=400
#         )

#     subscription.paystack_reference = reference
#     subscription.plan = plan_name
#     subscription.save(
#         update_fields=[
#             "paystack_reference",
#             "plan",
#             "updated_at",
#         ]
#     )

#     return Response(
#         {
#             "authorization_url": response_data["data"]["authorization_url"],
#             "access_code": response_data["data"]["access_code"],
#             "reference": reference,
#         },
#         status=200
#     )
    
    

# @api_view(["GET"])
# @permission_classes([IsAuthenticated])
# def verify_payment(request, reference):

#     # -----------------------------------
#     # Get user's subscription
#     # -----------------------------------

#     try:
#         subscription = request.user.subscription

#     except Subscription.DoesNotExist:
#         return Response(
#             {"detail": "Subscription not found."},
#             status=404
#         )

#     # -----------------------------------
#     # Validate payment reference
#     # -----------------------------------
    
    
#     if subscription.paystack_reference != reference:
#         return Response(
#             {"detail": "Invalid payment reference."},
#             status=400
#         )

#     # -----------------------------------
#     # Paystack headers
#     # -----------------------------------

#     headers = {
#         "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
#         "Content-Type": "application/json",
#     }

#     # -----------------------------------
#     # Verify transaction with Paystack
#     # -----------------------------------

#     try:

#         response = requests.get(
#             f"https://api.paystack.co/transaction/verify/{reference}",
#             headers=headers,
#             timeout=30,
#         )

#         response_data = response.json()

#     except requests.RequestException:

#         return Response(
#             {
#                 "detail":
#                 "Unable to connect to Paystack. "
#                 "Please try again."
#             },
#             status=503
#         )

#     # -----------------------------------
#     # Check Paystack response
#     # -----------------------------------

#     if not response_data.get("status"):

#         return Response(
#             {
#                 "detail": response_data.get(
#                     "message",
#                     "Payment verification failed."
#                 )
#             },
#             status=400
#         )

#     transaction = response_data.get("data", {})

#     payment_status = transaction.get("status")

#     # -----------------------------------
#     # Payment abandoned
#     # -----------------------------------

#     if payment_status == "abandoned":

#         return Response(
#             {
#                 "detail": (
#                     "Your payment was cancelled or abandoned. "
#                     "Your subscription has not been activated."
#                 ),
#                 "status": "abandoned",
#             },
#             status=400
#         )

#     # -----------------------------------
#     # Payment failed
#     # -----------------------------------

#     if payment_status == "failed":

#         return Response(
#             {
#                 "detail": (
#                     "Your payment could not be completed. "
#                     "Your subscription has not been activated."
#                 ),
#                 "status": "failed",
#             },
#             status=400
#         )

#     # -----------------------------------
#     # Payment not completed
#     # -----------------------------------

#     if payment_status != "success":

#         return Response(
#             {
#                 "detail": (
#                     "Payment has not been completed yet. "
#                     "Please try again."
#                 ),
#                 "status": payment_status,
#             },
#             status=400
#         )

#     # -----------------------------------
#     # Successful transaction
#     # -----------------------------------

#     transaction_id = transaction.get("id")

#     if not transaction_id:

#         return Response(
#             {
#                 "detail":
#                 "Paystack transaction ID was not found."
#             },
#             status=400
#         )

#     transaction_id = str(transaction_id)

#     # -----------------------------------
#     # IMPORTANT:
#     #
#     # Prevent the same payment from being
#     # processed more than once.
#     # -----------------------------------

#     if (
#         subscription.paystack_transaction_id
#         and
#         subscription.paystack_transaction_id == transaction_id
#     ):

        

#         return Response(
#             {
#                 "message":
#                 "Payment has already been processed.",
#                 "plan": subscription.plan,
#                 "status": subscription.status,
#                 "subscription_start":
#                     subscription.subscription_start,
#                 "subscription_end":
#                     subscription.subscription_end,
#                 "days_left":
#                     subscription.days_left,
#                 "premium":
#                     subscription.premium,
#             },
#             status=200
#         )

#     # -----------------------------------
#     # Process payment
#     # -----------------------------------

#     try:

#         # --------------------------------
#         # FIRST PAYMENT
#         # --------------------------------

#         if not subscription.paystack_transaction_id:

            

#             activate_subscription(
#                 subscription,
#                 transaction
#             )

#             message = (
#                 "Subscription activated successfully."
#             )

#         # --------------------------------
#         # NEW PAYMENT
#         #
#         # This branch is mainly for a
#         # legitimate new transaction.
#         # --------------------------------

#         else:

            
#             # ----------------------------
#             # Don't renew a subscription
#             # that has been marked as
#             # non-renewing/cancelled.
#             # ----------------------------

#             if subscription.cancel_at_period_end:

                

#                 return Response(
#                     {
#                         "message":
#                         "Payment received, but the "
#                         "subscription is marked as "
#                         "non-renewing."
#                     },
#                     status=200
#                 )

#             renew_subscription(
#                 subscription,
#                 transaction
#             )

#             message = (
#                 "Subscription renewed successfully."
#             )

#     except ValueError as e:

#         return Response(
#             {"detail": str(e)},
#             status=400
#         )

#     # -----------------------------------
#     # Return updated subscription
#     # -----------------------------------

#     return Response(
#         {
#             "message": message,
#             "plan": subscription.plan,
#             "status": subscription.status,
#             "subscription_start":
#                 subscription.subscription_start,
#             "subscription_end":
#                 subscription.subscription_end,
#             "days_left":
#                 subscription.days_left,
#             "premium":
#                 subscription.premium,
#         },
#         status=200
#     )
    
    
    
    
    
    
     

# def activate_subscription(subscription, transaction):

#     plan = subscription.plan
#     now = timezone.now()

#     # -----------------------------
#     # Determine subscription duration
#     # -----------------------------

#     if plan == "monthly":
#         duration = timedelta(days=30)

#     elif plan == "yearly":
#         duration = timedelta(days=365)

#     else:
#         raise ValueError("Invalid subscription plan.")

#     # -----------------------------
#     # Determine subscription end
#     # -----------------------------
#     # If the user still has trial time remaining,
#     # preserve it and add the purchased subscription
#     # duration to the trial end date.
#     #
#     # Example:
#     # Trial ends: August 30
#     # Monthly plan: 30 days
#     # New end: September 29
#     #
#     # If the trial has already expired, start the
#     # purchased subscription from now.

#     if subscription.trial_end and subscription.trial_end > now:

#         new_subscription_end = (
#             subscription.trial_end + duration
#         )

#     else:

#         new_subscription_end = (
#             now + duration
#         )

#     # -----------------------------
#     # First activation
#     # -----------------------------

#     if (
#         subscription.status != "active"
#         or not subscription.subscription_end
#         or subscription.subscription_end <= now
#     ):

#         subscription.status = "active"

#         # The paid subscription begins when payment
#         # is successfully processed.
#         subscription.subscription_start = now

#         subscription.subscription_end = (
#             new_subscription_end
#         )

#     # -----------------------------
#     # Existing active subscription
#     # -----------------------------

#     else:

#         # Do not renew a subscription that has been
#         # scheduled for cancellation.
#         if subscription.cancel_at_period_end:

#             raise ValueError(
#                 "Subscription is scheduled for cancellation."
#             )

#         # Existing active subscription:
#         # preserve its remaining time and add the
#         # newly purchased duration.
#         subscription.subscription_end = (
#             subscription.subscription_end + duration
#         )

#     # -----------------------------
#     # Paystack transaction
#     # -----------------------------

#     transaction_id = transaction.get("id")

#     if transaction_id:

#         subscription.paystack_transaction_id = str(
#             transaction_id
#         )

#     reference = transaction.get("reference")

#     if reference:

#         subscription.paystack_reference = reference

#     # -----------------------------
#     # Paystack customer
#     # -----------------------------

#     customer = transaction.get("customer", {})

#     customer_id = customer.get("id")
#     customer_code = customer.get("customer_code")

#     if customer_code:

#         subscription.paystack_customer_code = (
#             customer_code
#         )

#     # -----------------------------
#     # Paystack recurring subscription
#     # -----------------------------

#     if customer_id:

#         plan_code = settings.PAYSTACK_PLANS[
#             plan
#         ]["code"]

#         paystack_subscription = (
#             get_paystack_subscription(
#                 customer_id,
#                 plan_code
#             )
#         )

#         if paystack_subscription:

#             subscription.paystack_subscription_code = (
#                 paystack_subscription.get(
#                     "subscription_code",
#                     ""
#                 )
#             )

#             subscription.paystack_email_token = (
#                 paystack_subscription.get(
#                     "email_token"
#                 )
#             )

#     # -----------------------------
#     # Save subscription
#     # -----------------------------

#     subscription.save()

#     return subscription




# def renew_subscription(subscription, transaction):
#     now = timezone.now()

#     # ---------------------------------------
#     # Prevent duplicate transaction processing
#     # ---------------------------------------

#     transaction_id = transaction.get("id")

#     if not transaction_id:
#         raise ValueError(
#             "Missing Paystack transaction ID."
#         )

#     transaction_id = str(transaction_id)

#     if (
#         subscription.paystack_transaction_id
#         == transaction_id
#     ):
        
#         return subscription

#     # ---------------------------------------
#     # Determine renewal duration
#     # ---------------------------------------

#     if subscription.plan == "monthly":
#         duration = timedelta(days=30)

#     elif subscription.plan == "yearly":
#         duration = timedelta(days=365)

#     else:
#         raise ValueError(
#             "Invalid subscription plan."
#         )

#     # ---------------------------------------
#     # Extend existing subscription
#     # ---------------------------------------

#     if (
#         subscription.subscription_end
#         and subscription.subscription_end > now
#     ):
#         subscription.subscription_end += duration

#     else:
#         subscription.subscription_end = now + duration

#     subscription.status = "active"

#     # ---------------------------------------
#     # Save Paystack transaction
#     # ---------------------------------------

#     subscription.paystack_transaction_id = (
#         transaction_id
#     )

#     subscription.save(
#         update_fields=[
#             "status",
#             "subscription_end",
#             "paystack_transaction_id",
#             "updated_at",
#         ]
#     )

    
#     return subscription



# def get_paystack_subscription(customer_id, plan_code):

#     headers = {
#         "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
#         "Content-Type": "application/json",
#     }

#     try:
#         response = requests.get(
#             "https://api.paystack.co/subscription",
#             params={
#                 "customer": customer_id
#             },
#             headers=headers,
#             timeout=30,
#         )

#         response_data = response.json()

#     except requests.RequestException:
#         return None

#     if not response_data.get("status"):
#         return None

#     subscriptions = response_data.get("data", [])

#     for item in subscriptions:

#         if item.get("plan", {}).get(
#             "plan_code"
#         ) == plan_code:

#             return item

#     return None


# @api_view(["POST"])
# def paystack_webhook(request):

   

#     # ---------------------------------------
#     # Verify Paystack signature
#     # ---------------------------------------

#     signature = request.headers.get(
#         "x-paystack-signature"
#     )

#     if not signature:
#         return Response(
#             {"detail": "Missing Paystack signature."},
#             status=400
#         )

#     secret_key = settings.PAYSTACK_SECRET_KEY

#     computed_signature = hmac.new(
#         secret_key.encode("utf-8"),
#         request.body,
#         hashlib.sha512
#     ).hexdigest()

#     if not hmac.compare_digest(
#         computed_signature,
#         signature
#     ):
#         return Response(
#             {"detail": "Invalid signature."},
#             status=400
#         )

#     event = request.data
#     event_type = event.get("event")
    
   

#     # ---------------------------------------
#     # Failed payment
#     # ---------------------------------------

#     if event_type in [
#         "charge.failed",
#         "invoice.payment_failed",
#     ]:

#         print("PAYMENT FAILED")
#         print(
#             "FAILED PAYMENT DATA:",
#             event.get("data", {})
#         )

#         return Response(
#             {
#                 "message":
#                     "Payment failed. Subscription was not renewed."
#             },
#             status=200
#         )

#     # ---------------------------------------
#     # Subscription no longer renewing
#     # ---------------------------------------

#     if event_type == "subscription.not_renew":

#         subscription_data = event.get("data", {})

#         subscription_code = subscription_data.get(
#             "subscription_code"
#         )

#         if not subscription_code:
#             return Response(
#                 {
#                     "message":
#                         "Missing subscription code."
#                 },
#                 status=200
#             )

#         subscription = (
#             Subscription.objects
#             .filter(
#                 paystack_subscription_code=subscription_code
#             )
#             .first()
#         )

#         if subscription:

#             subscription.cancel_at_period_end = True

#             if not subscription.cancelled_at:
#                 subscription.cancelled_at = timezone.now()

#             subscription.save(
#                 update_fields=[
#                     "cancel_at_period_end",
#                     "cancelled_at",
#                     "updated_at",
#                 ]
#             )

#         return Response(
#             {
#                 "message":
#                     "Subscription marked as non-renewing."
#             },
#             status=200
#         )

#     # ---------------------------------------
#     # Subscription disabled
#     # ---------------------------------------

#     if event_type == "subscription.disable":

#         subscription_data = event.get("data", {})

#         subscription_code = subscription_data.get(
#             "subscription_code"
#         )

#         if not subscription_code:
#             return Response(
#                 {
#                     "message":
#                         "Missing subscription code."
#                 },
#                 status=200
#             )

#         subscription = (
#             Subscription.objects
#             .filter(
#                 paystack_subscription_code=subscription_code
#             )
#             .first()
#         )

#         if subscription:

#             subscription.cancel_at_period_end = True

#             if not subscription.cancelled_at:
#                 subscription.cancelled_at = timezone.now()

#             subscription.save(
#                 update_fields=[
#                     "cancel_at_period_end",
#                     "cancelled_at",
#                     "updated_at",
#                 ]
#             )

#         return Response(
#             {
#                 "message":
#                     "Subscription marked as disabled."
#             },
#             status=200
#         )

#     # ---------------------------------------
#     # Ignore other events
#     # ---------------------------------------

#     if event_type != "charge.success":

#         return Response(
#             {
#                 "message":
#                     "Event ignored."
#             },
#             status=200
#         )

#     # ---------------------------------------
#     # Successful payment
#     # ---------------------------------------

#     transaction = event.get("data", {})

#     reference = transaction.get("reference")

#     if not reference:

#         return Response(
#             {
#                 "detail":
#                     "Missing transaction reference."
#             },
#             status=400
#         )

#     # ---------------------------------------
#     # Find subscription by reference
#     # ---------------------------------------

#     subscription = None

#     try:

#         subscription = Subscription.objects.get(
#             paystack_reference=reference
#         )

#     except Subscription.DoesNotExist:

#         pass

#     # ---------------------------------------
#     # Fallback: find by Paystack customer code
#     # ---------------------------------------

#     if subscription is None:

#         customer = transaction.get(
#             "customer",
#             {}
#         )

#         customer_code = customer.get(
#             "customer_code"
#         )

#         if customer_code:

#             subscription = (
#                 Subscription.objects
#                 .filter(
#                     paystack_customer_code=customer_code
#                 )
#                 .first()
#             )

#     # ---------------------------------------
#     # Subscription could not be identified
#     # ---------------------------------------

#     if subscription is None:

#         return Response(
#             {
#                 "detail":
#                     "Unable to identify the SmartNotes subscription."
#             },
#             status=404
#         )

#     # ---------------------------------------
#     # Process successful payment
#     # ---------------------------------------

#     try:

#         # -----------------------------------
#         # First payment
#         # -----------------------------------

#         if not subscription.paystack_subscription_code:

#             activate_subscription(
#                 subscription,
#                 transaction
#             )

#             message = (
#                 "Subscription activated successfully."
#             )

#         # -----------------------------------
#         # Recurring payment
#         # -----------------------------------

#         else:

#             renew_subscription(
#                 subscription,
#                 transaction
#             )

#             message = (
#                 "Subscription renewed successfully."
#             )

#     except ValueError as e:

#         return Response(
#             {
#                 "detail": str(e)
#             },
#             status=400
#         )

#     # ---------------------------------------
#     # Success
#     # ---------------------------------------

#     return Response(
#         {
#             "message": message,
#         },
#         status=200
#     )



# def disable_paystack_subscription(subscription):

#     if not subscription.paystack_subscription_code:
#         return False, "No Paystack subscription found."

#     if not subscription.paystack_email_token:
#         return False, "Missing Paystack subscription verification token."

#     headers = {
#         "Authorization":
#             f"Bearer {settings.PAYSTACK_SECRET_KEY}",
#         "Content-Type": "application/json",
#     }

#     data = {
#         "code": subscription.paystack_subscription_code,
#         "token": subscription.paystack_email_token,
#     }

#     try:

#         response = requests.post(
#             "https://api.paystack.co/subscription/disable",
#             json=data,
#             headers=headers,
#             timeout=30,
#         )

#         response_data = response.json()

#     except requests.RequestException:

#         return False, "Unable to contact Paystack."

#     if not response_data.get("status"):

#         return False, response_data.get(
#             "message",
#             "Unable to cancel the Paystack subscription."
#         )

#     return True, None


# @api_view(["POST"])
# @permission_classes([IsAuthenticated])
# def cancel_subscription(request):

#     subscription = request.user.subscription

#     # Make sure the user actually has an active subscription
#     if not subscription.is_active:
#         return Response(
#             {
#                 "detail": "You do not have an active subscription."
#             },
#             status=400
#         )

#     # Prevent cancelling twice
#     if subscription.cancel_at_period_end:
#         return Response(
#             {
#                 "detail":
#                 "Your subscription is already scheduled for cancellation."
#             },
#             status=400
#         )

#     # Make sure Paystack information exists
#     if not subscription.paystack_subscription_code:
#         return Response(
#             {
#                 "detail":
#                 "We could not find your Paystack subscription."
#             },
#             status=400
#         )

#     if not subscription.paystack_email_token:
#         return Response(
#             {
#                 "detail":
#                 "We could not verify your Paystack subscription."
#             },
#             status=400
#         )

#     success, error_message = disable_paystack_subscription(
#         subscription
#     )

#     if not success:

#         if error_message == "Unable to contact Paystack.":

#             return Response(
#                 {
#                     "detail": error_message
#                 },
#                 status=503
#             )

#         return Response(
#             {
#                 "detail": error_message
#             },
#             status=400
#         )

#     # --------------------------------
#     # Paystack cancellation succeeded
#     # --------------------------------

#     subscription.cancel_at_period_end = True
#     subscription.cancelled_at = timezone.now()

#     subscription.save(
#         update_fields=[
#             "cancel_at_period_end",
#             "cancelled_at",
#             "updated_at",
#         ]
#     )

#     return Response(
#         {
#             "message":
#                 "Your subscription has been cancelled. "
#                 "You will continue to have premium access "
#                 "until the end of your current billing period.",

#             "status": subscription.status,

#             "cancelled_at":
#                 subscription.cancelled_at,

#             "subscription_end":
#                 subscription.subscription_end,

#             "cancel_at_period_end":
#                 subscription.cancel_at_period_end,
#         },
#         status=200
#     )
    
    
    
    
    
    