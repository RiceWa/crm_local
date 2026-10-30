from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponseNotAllowed
from .forms import ContactForm
from .models import Contact

# Create your views here.

def contact_list(request):
    contacts = Contact.objects.all()
    return render(request, "contacts/list.html", {"contacts": contacts})

def contact_create(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("contact_list")
    else:
        form = ContactForm()
    return render(request, "contacts/form.html", {"form": form, "is_new": True})

def contact_edit(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    if request.method == "POST":
        form = ContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            return redirect("contact_list")
    else:
        form = ContactForm(instance=contact)
    return render(request, "contacts/form.html", {"form": form, "contact": contact})

def contact_delete(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    
    if request.method == "GET":
        return render(request, "contacts/confirm_delete.html", {"contact": contact})
    
    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])
    contact_delete()
    return redirect("contact_list")