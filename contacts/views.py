from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponseNotAllowed
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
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

@login_required
@permission_required("contacts.change_contact", raise_exception=True)
def contact_edit(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    if request.method == "POST":
        form = ContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, f"Saved {contact.name}")
            return redirect("contact_list")
    else:
        form = ContactForm(instance=contact)
    return render(request, "contacts/form.html", {"form": form, "contact": contact})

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