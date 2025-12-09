from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum
from .models import Volunteer, Book, Recipient, Distribution,RecipientReport,Profile,User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.utils import timezone
from django.utils.timezone import now
from datetime import timedelta, date
import json
from django.db.models.functions import TruncDate

def index(request):

    # Only admin can access
    if not request.user.is_superuser:
        return redirect('demo:login')

    # Total books in stock
    total_books = Book.objects.aggregate(total=Sum('total_stock'))['total'] or 0

    # Last 7 days
    today = date.today()
    last_week = today - timedelta(days=6)

    # -------------------------------
    # Books Distributed to PEOPLE
    # -------------------------------
    people_qs = (
        Distribution.objects
        .filter(timestamp__date__range=[last_week, today])
        .annotate(day=TruncDate('timestamp'))
        .values('day')
        .annotate(total=Sum('quantity'))
        .order_by('day')
    )

    dist_people_labels = [item['day'].strftime('%d %b') for item in people_qs]
    dist_people_data   = [item['total'] for item in people_qs]

    # -------------------------------
    # Books Given to RECIPIENTS
    # -------------------------------
    rec_qs = (
        Distribution.objects
        .filter(timestamp__date__range=[last_week, today])
        .annotate(day=TruncDate('timestamp'))
        .values('day')
        .annotate(total=Sum('quantity'))
        .order_by('day')
    )

    dist_rec_labels = [item['day'].strftime('%d %b') for item in rec_qs]
    dist_rec_data   = [item['total'] for item in rec_qs]

    # -------------------------------
    # Context (JSON-safe)
    # -------------------------------
    context = {
        'total_books': total_books,
        'dist_people_labels': json.dumps(dist_people_labels),
        'dist_people_data': json.dumps(dist_people_data),
        'dist_rec_labels': json.dumps(dist_rec_labels),
        'dist_rec_data': json.dumps(dist_rec_data),
    }

    return render(request, 'demo/index.html', context)


def volunteer_list_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        if not name:
            messages.error(request, "Name is required.")
        else:
            Volunteer.objects.create(name=name, phone=phone, email=email)
            messages.success(request, "Volunteer added.")
            return redirect('demo:volunteer_list_create')

    volunteers = Volunteer.objects.order_by('-created_at')
    return render(request, 'demo/volunteers.html', {'volunteers': volunteers})

def book_list_create(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        language = request.POST.get('language') or 'Nepali'
        stock = request.POST.get('stock') or 0
        price = request.POST.get('price') or 0
        try:
            stock = int(stock)
            price = int(price)
        except ValueError:
            stock = 0
            price = 0
        if not title:
            messages.error(request, "Title required.")
        else:
            Book.objects.create(title=title, language=language, total_stock=stock, price=price)
            messages.success(request, "Book added.")
            return redirect('demo:book_list_create')
    books = Book.objects.order_by('title')
    return render(request, 'demo/books.html', {'books': books})

def recipient_list_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        if not name:
            messages.error(request, "Name required.")
        else:
            Recipient.objects.create(name=name, phone=phone, address=address)
            messages.success(request, "Recipient added.")
            return redirect('demo:recipient_list_create')
    recipients = Recipient.objects.order_by('-created_at')
    return render(request, 'demo/recipients.html', {'recipients': recipients})

@login_required
def distribution_create(request):
    volunteers = Volunteer.objects.all()
    books = Book.objects.all()
    recipients = Recipient.objects.all()

    if request.method == 'POST':
        vol_id = request.POST.get('volunteer')
        rec_id = request.POST.get('recipient')
        book_id = request.POST.get('book')
        qty = request.POST.get('quantity') or 1

        try:
            qty = int(qty)
        except ValueError:
            messages.error(request, "Quantity must be a number.")
            return redirect('demo:distribution_create')

        if qty <= 0:
            messages.error(request, "Quantity should be at least 1.")
            return redirect('demo:distribution_create')

        volunteer = get_object_or_404(Volunteer, id=vol_id)
        recipient = get_object_or_404(Recipient, id=rec_id)
        book = get_object_or_404(Book, id=book_id)

        if book.total_stock < qty:
            messages.error(request, "Not enough stock.")
            return redirect('demo:distribution_create')

        # reduce stock atomically (simple approach)
        book.total_stock -= qty
        book.save()

        Distribution.objects.create(
            volunteer=volunteer,
            recipient=recipient,
            book=book,
            quantity=qty,
            created_by=request.user
        )
        messages.success(request, "Book distributed successfully.")
        return redirect('demo:print_receipt')

    return render(request, 'demo/distribute.html', {
        'volunteers': volunteers,
        'books': books,
        'recipients': recipients
    })

@login_required
def distribution_list(request):
    records = Distribution.objects.select_related('volunteer','recipient','book').order_by('-timestamp')
    return render(request, 'demo/distributions_history.html', {'records': records})


def print_receipt(request):

    volunteers = Volunteer.objects.all()
    recipients = Recipient.objects.all()
    books = Book.objects.all()

    if request.method == "POST":
        volunteer_id = request.POST.get("volunteer")
        recipient_id = request.POST.get("recipient")
        book_id = request.POST.get("book")
        quantity = int(request.POST.get("quantity"))

        volunteer = Volunteer.objects.get(id=volunteer_id)
        recipient = Recipient.objects.get(id=recipient_id)
        book = Book.objects.get(id=book_id)

        # PRICE COMING FROM BOOK MODEL
        price = book.price  
        total_price = price * quantity

        # SAVE INTO DISTRIBUTION TABLE
        Distribution.objects.create(
            volunteer=volunteer,
            recipient=recipient,
            book=book,
            quantity=quantity,
            created_by=request.user
        )

        # NOW SHOW RECEIPT PAGE
        return render(request, "demo/receipt_print.html", {
            "volunteer": volunteer,
            "recipient": recipient,
            "book": book,
            "quantity": quantity,
            "price": price,
            "total_price": total_price,
            "date": timezone.now().strftime("%Y-%m-%d")
        })

    return render(request, "demo/distribute.html", {
        "volunteers": volunteers,
        "recipients": recipients,
        "books": books
    })


# For Recipents report
@login_required
def recipient_report(request):
    if request.user.profile.role != 'recipient':
        return redirect('demo:index')

    if request.method == 'POST':
        books_received = int(request.POST.get('books_received',0))
        books_distributed = int(request.POST.get('books_distributed',0))
        notes = request.POST.get('notes','')

        RecipientReport.objects.create(
            recipient=request.user,
            books_received=books_received,
            books_distributed=books_distributed,
            notes=notes
        )
        messages.success(request, "Daily report submitted!")
        return redirect('demo:recipient_report')

    reports = RecipientReport.objects.filter(recipient=request.user).order_by('-date')
    return render(request,'demo/recipient_report.html',{'reports':reports})


# for login page
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            # If user has profile → volunteer / recipient
            if hasattr(user, 'profile'):
                if user.profile.role == 'volunteer':
                    return redirect('demo:volunteer_distribute')
                elif user.profile.role == 'recipient':
                    return redirect('demo:recipient_report')

            # If admin
            if user.is_superuser:
                return redirect('demo:index')

            return redirect('demo:login')  # fallback

        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'demo/login.html')

# for logout
@login_required
def user_logout(request):
    logout(request)
    return redirect('demo:login')

# for signup
def recipient_signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        name = request.POST.get('name')  # recipient's real name
        address = request.POST.get('address')

        # Basic validations
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('demo:recipient_signup')
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect('demo:recipient_signup')

        # Create user
        user = User.objects.create_user(username=username, password=password, first_name=name)
        # Create profile
        Profile.objects.create(user=user, role='recipient')

        messages.success(request, "Signup successful! You can now log in.")
        return redirect('demo:login')

    return render(request, 'demo/recipient_signup.html')

# for dashboard
# def admin_dashboard(request):
#     if not request.user.is_superuser:
#         return redirect('demo:login')   # only admin can view
    
#     today = timezone.now().date()
#     last_7_days = today - timedelta(days=6)

#     # 1) Books distributed to PEOPLE (from reports)
#     reports = RecipientReport.objects.filter(date__range=[last_7_days, today])
#     dist_people_labels = [r.date.strftime("%b %d") for r in reports]
#     dist_people_data = [r.books_distributed for r in reports]

#     # 2) Books distributed to RECIPIENTS (volunteer distribution)
#     dist_recipients = Distribution.objects.filter(date__range=[last_7_days, today])
#     dist_rec_labels = [r.date.strftime("%b %d") for r in dist_recipients]
#     dist_rec_data = [r.books_given for r in dist_recipients]

#     return render(request, "demo/admin_dashboard.html", {
#         "dist_people_labels": dist_people_labels,
#         "dist_people_data": dist_people_data,
#         "dist_rec_labels": dist_rec_labels,
#         "dist_rec_data": dist_rec_data,
#     })


