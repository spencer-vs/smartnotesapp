import resend
import html

from django.conf import settings


resend.api_key = settings.RESEND_API_KEY


def send_reset_email(to_email, reset_link):
    resend.Emails.send({
        "from": settings.FROM_EMAIL,
        "to": [to_email],
        "subject": "Reset Your SmartNotes Password",
        "html": f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px;
                    margin: 0 auto; padding: 30px;
                    background-color: #f7f7f7;">
            <div style="background-color: #00030E; padding: 30px;
                        border-radius: 12px; text-align: center;">
                <h2 style="color: #FFB300;">SmartNotes</h2>
                <p style="color: #FFFFFF;">Password Reset</p>
                <p style="color: #CCCCCC; line-height: 1.6;">
                    We received a request to reset your SmartNotes
                    password. Tap the button below to create a new password.
                </p>
                <a href="{reset_link}"
                   style="display: inline-block; background-color: #FFB300;
                          color: #00030E; padding: 14px 24px;
                          border-radius: 8px; text-decoration: none;
                          font-weight: bold;">
                    Reset Password
                </a>
                <p style="color: #777980; font-size: 12px; margin-top: 25px;">
                    If you did not request a password reset, you can
                    safely ignore this email.
                </p>
            </div>
        </div>
        """
    })


def send_welcome_email(to_email, username):

    safe_username = html.escape(username)

    resend.Emails.send({
        "from": settings.FROM_EMAIL,
        "to": [to_email],
        "subject": "Welcome to SmartNotes!",
        "html": f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px;
                    margin: 0 auto; padding: 30px;
                    background-color: #f7f7f7;">
            <div style="background-color: #00030E; padding: 30px;
                        border-radius: 12px; text-align: center;">
                <h2 style="color: #FFB300;">SmartNotes</h2>

                <h3 style="color: #FFFFFF;">
                    Welcome, {safe_username}!
                </h3>

                <p style="color: #CCCCCC; line-height: 1.7;">
                    We're excited to have you join SmartNotes.
                    Your account has been created successfully.
                </p>

                <p style="color: #CCCCCC; line-height: 1.7;">
                    You can now use SmartNotes to turn your learning
                    materials into notes, generate quizzes, and
                    organise your learning activities.
                </p>

                <p style="color: #FFB300; margin-top: 25px;">
                    Happy learning!
                </p>
            </div>
        </div>
        """
    })


def send_account_deletion_email(to_email, username):

    safe_username = html.escape(username)

    resend.Emails.send({
        "from": settings.FROM_EMAIL,
        "to": [to_email],
        "subject": "Your SmartNotes Account Has Been Deleted",
        "html": f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px;
                    margin: 0 auto; padding: 30px;
                    background-color: #f7f7f7;">
            <div style="background-color: #00030E; padding: 30px;
                        border-radius: 12px; text-align: center;">
                <h2 style="color: #FFB300;">SmartNotes</h2>

                <h3 style="color: #FFFFFF;">
                    Account Deletion Confirmation
                </h3>

                <p style="color: #CCCCCC; line-height: 1.7;">
                    Hello {safe_username},
                </p>

                <p style="color: #CCCCCC; line-height: 1.7;">
                    This email confirms that your SmartNotes account
                    has been successfully deleted.
                </p>

                <p style="color: #CCCCCC; line-height: 1.7;">
                    We're sorry to see you go. Thank you for being
                    part of SmartNotes.
                </p>
            </div>
        </div>
        """
    })


def send_complaint_email(
    user_email,
    username,
    subject,
    message
):
    safe_username = html.escape(username)
    safe_email = html.escape(user_email)
    safe_subject = html.escape(subject)
    safe_message = html.escape(message).replace("\n", "<br>")

    resend.Emails.send({
        "from": settings.FROM_EMAIL,
        "to": [settings.SUPPORT_EMAIL],
        "reply_to": user_email,
        "subject": f"SmartNotes Complaint: {subject}",
        "html": f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px;
                    margin: 0 auto; padding: 30px;
                    background-color: #f7f7f7;">
            <div style="background-color: #00030E; padding: 30px;
                        border-radius: 12px;">
                <h2 style="color: #FFB300; text-align: center;">
                    SmartNotes Complaint
                </h2>

                <p style="color: #CCCCCC;">
                    <strong>Username:</strong> {safe_username}
                </p>

                <p style="color: #CCCCCC;">
                    <strong>Email:</strong> {safe_email}
                </p>

                <p style="color: #CCCCCC;">
                    <strong>Subject:</strong> {safe_subject}
                </p>

                <hr style="border-color: #444;">

                <p style="color: #FFFFFF;">
                    <strong>Complaint:</strong>
                </p>

                <p style="color: #CCCCCC; line-height: 1.7;">
                    {safe_message}
                </p>
            </div>
        </div>
        """
    })