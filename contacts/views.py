from datetime import timedelta

from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponseNotAllowed
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.utils import timezone

from .forms import ContactForm
from .models import Contact, ContactLock

LOCK_TIMEOUT = timedelta(minutes=15)


def _acquire_lock(contact, user):
    now = timezone.now()
    lock, created = ContactLock.objects.get_or_create(
        contact=contact,
        defaults={"locked_by": user},
    )
    if created:
        return True
    if lock.locked_by == user or now - lock.locked_at > LOCK_TIMEOUT:
        lock.locked_by = user
        lock.locked_at = now
        lock.save()
        return True
    return False


@login_required
def contact_list(request):
    contacts = Contact.objects.all()
    return render(request, "contacts/list.html", {"contacts": contacts})


@login_required
@permission_required("contacts.add_contact", raise_exception=True)
def contact_create(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save()
            messages.success(request, f"Added {contact.name}")
            return redirect("contact_list")
    else:
        form = ContactForm()
    return render(request, "contacts/form.html", {"form": form, "is_new": True})


@login_required
@permission_required("contacts.change_contact", raise_exception=True)
def contact_edit(request, pk):
    contact = get_object_or_404(Contact, pk=pk)

    if request.method != "POST":
        if not _acquire_lock(contact, request.user):
            return render(request, "contacts/locked.html", {
                "contact": contact,
                "lock": contact.lock,
            })
        form = ContactForm(instance=contact)
        return render(request, "contacts/form.html", {"form": form, "contact": contact})

    form = ContactForm(request.POST, instance=contact)
    if not form.is_valid():
        return render(request, "contacts/form.html", {"form": form, "contact": contact})

    form.save()
    ContactLock.objects.filter(contact=contact).delete()
    messages.success(request, f"Saved {contact.name}.")
    return redirect("contact_list")


@login_required
@permission_required("contacts.change_contact", raise_exception=True)
def contact_unlock(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    ContactLock.objects.filter(contact=contact, locked_by=request.user).delete()
    return redirect("contact_list")


@login_required
@permission_required("contacts.delete_contact", raise_exception=True)
def contact_delete(request, pk):
    contact = get_object_or_404(Contact, pk=pk)

    if request.method == "GET":
        return render(request, "contacts/confirm_delete.html", {"contact": contact})

    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])

    contact.delete()
    messages.success(request, f"Deleted {contact.name}")
    return redirect("contact_list")
