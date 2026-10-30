from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponseNotAllowed
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import F
from django.utils import timezone
from .forms import ContactForm
from .models import Contact

# Create your views here.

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

EDITABLE_FIELDS = ["name", "company", "email", "phone", "status"]

@login_required
@permission_required("contacts.change_contact", raise_exception=True)
def contact_edit(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    if request.method != "POST":
        form = ContactForm(instance=contact, initial={"version": contact.version})
        return render(request, "contacts/form.html", {"form": form, "contact": contact})

    form = ContactForm(request.POST, instance=contact)
    if not form.is_valid():
        return render(request, "contacts/form.html", {"form": form, "contact": contact})

    loaded_version = form.cleaned_data.get("version")
    changes = {f: form.cleaned_data[f] for f in EDITABLE_FIELDS}

    updated = Contact.objects.filter(pk=pk, version=loaded_version).update(
        **changes,
        version=F("version") + 1,
        updated_at=timezone.now(),
    )

    if updated:
        messages.success(request, f"Saved {changes['name']}.")
        return redirect("contact_list")

    # Fetch what was saved by the other user
    current = Contact.objects.filter(pk=pk).first()
    if current is None:
        messages.error(request, "This contact was deleted by someone else while you were editing.")
        return redirect("contact_list")

    # List and show the differences
    differences = []
    for field_name in EDITABLE_FIELDS:
        mine = changes[field_name]
        theirs = getattr(current, field_name)
        if mine != theirs:
            differences.append({
                "label": field_name.replace("_", " ").title(),
                "mine": mine,
                "theirs": theirs,
            })

    # Get user's edits for saving changes
    data = request.POST.copy()
    data["version"] = current.version
    retry_form = ContactForm(data)

    return render(
        request,
        "contacts/conflict.html",
        {"form": retry_form, "contact": current, "differences": differences},
        status=409,
    )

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