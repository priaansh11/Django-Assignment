import csv
import io
import logging
from datetime import datetime

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_daily_email(self):
    """
    Scheduled Celery task: Send a daily digest email to all active users.

    Runs every day at 6 AM UTC (configured in CELERY_BEAT_SCHEDULE).
    The task itself skips execution on Saturdays (weekday=5) and Sundays (weekday=6),
    providing a double layer of safety beyond the cron schedule.
    """
    try:
        today = datetime.utcnow()
        weekday = today.weekday()  # 0=Monday ... 4=Friday, 5=Saturday, 6=Sunday

        if weekday in (5, 6):
            day_name = 'Saturday' if weekday == 5 else 'Sunday'
            logger.info(f'[send_daily_email] Skipping — today is {day_name}.')
            return {'status': 'skipped', 'reason': f'Weekend ({day_name})'}

        from users.models import User

        # Optimized: only select the fields we need
        active_users = User.objects.filter(is_active=True).values_list('email', flat=True)
        recipient_emails = list(filter(None, active_users))  # Remove blank emails

        if not recipient_emails:
            logger.warning('[send_daily_email] No active users with emails found.')
            return {'status': 'skipped', 'reason': 'No recipients'}

        subject = f'🍳 Recipe Platform Daily Digest — {today.strftime("%B %d, %Y")}'
        message = (
            f'Hello Chef!\n\n'
            f'Welcome to your daily update from Recipe Platform.\n'
            f'Check out the latest recipes shared by our sellers today!\n\n'
            f'Visit the platform to discover new dishes and leave your ratings.\n\n'
            f'Happy cooking!\n'
            f'— The Recipe Platform Team'
        )

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_emails,
            fail_silently=False,
        )

        logger.info(
            f'[send_daily_email] Sent to {len(recipient_emails)} users on '
            f'{today.strftime("%A, %B %d, %Y")}.'
        )
        return {'status': 'success', 'recipients': len(recipient_emails)}

    except Exception as exc:
        logger.error(f'[send_daily_email] Error: {exc}', exc_info=True)
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=600)
def export_users_to_s3(self):
    """
    Weekly Celery task: Export all user data to AWS S3 as a CSV file.

    Runs every Monday at 00:00 UTC (configured in CELERY_BEAT_SCHEDULE).
    Uploads a file named 'exports/users_YYYY-MM-DD.csv' to the configured S3 bucket.

    Gracefully skips if AWS credentials are not configured (dev environment).
    """
    try:
        aws_key = getattr(settings, 'AWS_ACCESS_KEY_ID', '')
        aws_secret = getattr(settings, 'AWS_SECRET_ACCESS_KEY', '')
        bucket_name = getattr(settings, 'AWS_STORAGE_BUCKET_NAME', '')

        if not all([aws_key, aws_secret, bucket_name]):
            logger.warning(
                '[export_users_to_s3] AWS credentials not configured. '
                'Skipping S3 upload. Set AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, '
                'and AWS_STORAGE_BUCKET_NAME in your .env file.'
            )
            return {'status': 'skipped', 'reason': 'AWS credentials not configured'}

        from users.models import User
        import boto3

        # Fetch all user data — only the needed columns for efficiency
        users = User.objects.all().values(
            'id', 'username', 'email', 'user_type',
            'is_active', 'is_staff', 'date_joined', 'last_login'
        )

        # Build CSV in memory
        output = io.StringIO()
        fieldnames = [
            'id', 'username', 'email', 'user_type',
            'is_active', 'is_staff', 'date_joined', 'last_login'
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        for user in users:
            writer.writerow(user)

        csv_content = output.getvalue().encode('utf-8')

        # Upload to S3
        s3_client = boto3.client(
            's3',
            aws_access_key_id=aws_key,
            aws_secret_access_key=aws_secret,
            region_name=getattr(settings, 'AWS_S3_REGION_NAME', 'us-east-1'),
        )

        date_str = datetime.utcnow().strftime('%Y-%m-%d')
        s3_key = f'exports/users_{date_str}.csv'

        s3_client.put_object(
            Bucket=bucket_name,
            Key=s3_key,
            Body=csv_content,
            ContentType='text/csv',
        )

        user_count = User.objects.count()
        logger.info(
            f'[export_users_to_s3] Exported {user_count} users to '
            f's3://{bucket_name}/{s3_key}'
        )
        return {
            'status': 'success',
            'bucket': bucket_name,
            'key': s3_key,
            'user_count': user_count,
        }

    except Exception as exc:
        logger.error(f'[export_users_to_s3] Error: {exc}', exc_info=True)
        raise self.retry(exc=exc)
