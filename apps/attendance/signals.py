from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.auth import get_user_model

from .models import CourseAssignmentRequest, AdminNotification

User = get_user_model()


def _admin_recipients():
    # Prefer ADMINS setting if present, otherwise use staff user emails
    admins = getattr(settings, 'ADMINS', None)
    if admins:
        return [email for name, email in admins if email]
    return list(User.objects.filter(is_staff=True).exclude(email='').values_list('email', flat=True))


def _send_template_mail(subject, tpl_txt, tpl_html, context, recipients):
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', getattr(settings, 'SERVER_EMAIL', 'noreply@localhost'))
    text_body = render_to_string(tpl_txt, context)
    html_body = render_to_string(tpl_html, context)
    msg = EmailMultiAlternatives(subject, text_body, from_email, recipients)
    msg.attach_alternative(html_body, "text/html")
    try:
        msg.send(fail_silently=True)
    except Exception:
        pass


@receiver(post_save, sender=CourseAssignmentRequest)
def on_assignment_request(sender, instance, created, **kwargs):
    if not created:
        return
    recipients = _admin_recipients()
    if not recipients:
        return
    subject = f'Course assignment request: {instance.teacher.user.username}'
    context = {'request': instance, 'site_url': getattr(settings, 'SITE_URL', 'http://localhost:8000')}
    _send_template_mail(subject, 'emails/assignment_request.txt', 'emails/assignment_request.html', context, recipients)


@receiver(post_save, sender=AdminNotification)
def on_admin_notification(sender, instance, created, **kwargs):
    if not created:
        return
    recipients = _admin_recipients()
    if not recipients:
        return
    subject = f'Notification: {instance.subject}'
    context = {'notification': instance, 'site_url': getattr(settings, 'SITE_URL', 'http://localhost:8000')}
    _send_template_mail(subject, 'emails/admin_notification.txt', 'emails/admin_notification.html', context, recipients)