"""Authenticated, CSRF-protected replacement of the account email."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.utils.translation import gettext as _
from django.views import View
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.generic import FormView

from accounts.account_security import (
    cancel_email_change, confirm_email_change, email_change_preview,
    request_email_change,
)
from accounts.forms import AetherEmailChangeForm
from accounts.public_rate_limits import (
    PublicRequestAction, consume_public_request, public_request_retry_after,
)


@method_decorator(never_cache, name="dispatch")
@method_decorator(sensitive_post_parameters("password"), name="dispatch")
class EmailChangeView(LoginRequiredMixin, FormView):
    """Reauthenticate and request a replacement without changing login."""

    template_name = "accounts/email_change.html"
    form_class = AetherEmailChangeForm
    success_url = reverse_lazy("profile")

    def post(self, request, *args, **kwargs):
        """Limit password guesses per authenticated account."""
        action = PublicRequestAction.CHANGE_EMAIL_USER
        if not consume_public_request(action, str(request.user.pk)):
            response = HttpResponse(
                _("Too many requests. Please try again later."), status=429,
                content_type="text/plain; charset=utf-8",
            )
            response["Retry-After"] = str(public_request_retry_after(action))
            return response
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        """Queue the new-address link after checking the current password."""
        try:
            request_email_change(
                self.request.user.pk, form.cleaned_data["new_email"],
                form.cleaned_data["password"],
            )
        except ValidationError as error:
            form.add_error(None, error)
            return self.form_invalid(form)
        messages.success(
            self.request, _("A confirmation email has been queued."),
        )
        return super().form_valid(form)


@method_decorator(never_cache, name="dispatch")
class EmailChangeCancelView(LoginRequiredMixin, View):
    """Allow an authenticated user to invalidate their outstanding link."""

    def post(self, request, *args, **kwargs):
        """Cancel the pending change; the current address is unchanged."""
        cancel_email_change(request.user.pk)
        messages.success(request, _("The email change request was cancelled."))
        return redirect("profile")


@method_decorator(never_cache, name="dispatch")
class EmailChangeConfirmView(View):
    """Require the matching authenticated account and a deliberate POST."""

    def dispatch(self, request, *args, **kwargs):
        """Prevent the sensitive path from becoming a referrer."""
        response = super().dispatch(request, *args, **kwargs)
        response["Referrer-Policy"] = "no-referrer"
        return response

    def get(self, request, job_id, token):
        """Show confirmation, never send the token to a login redirect."""
        job = None
        if request.user.is_authenticated:
            job = email_change_preview(request.user, job_id, token)
        return render(request, "accounts/email_change_confirm.html", {
            "job": job,
        })

    def post(self, request, job_id, token):
        """Verify ownership and consume the proposal in one transaction."""
        if request.user.is_authenticated and confirm_email_change(
            request.user.pk, job_id, token,
        ):
            messages.success(
                request, _("Your email address has been changed."),
            )
        else:
            messages.error(
                request,
                _("This verification link is invalid or has expired."),
            )
        destination = "profile" if request.user.is_authenticated else "login"
        return redirect(destination)
