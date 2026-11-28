"""Process account security emails independently from HTTP requests."""

import logging
from time import sleep

from django.core.management.base import BaseCommand

from accounts.management.commands._email_queue_common import EmailQueueMixin
from accounts.security_email_worker import deliver_next_security_email


logger = logging.getLogger("aether.email_worker")


class Command(EmailQueueMixin, BaseCommand):
    """Process verification of new addresses and security notifications."""

    help = "Process account security email jobs using a trusted public origin."
    error_message = "Security email processing failed."
    error_event = "security_email.worker_iteration_failed"
    stopped_message = "Security email worker stopped."

    def handle(self, *_args, **options):
        """Use the existing resilient polling loop."""
        self.run_worker(
            options, deliver_next_security_email, sleep, logger.error,
            self.stdout.write,
        )
