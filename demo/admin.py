# Register your models here.
from django.contrib import admin
from .models import Volunteer, Book, Recipient, Distribution , RecipientReport

@admin.register(Volunteer)
class VolunteerAdmin(admin.ModelAdmin):
    list_display = ('id','name','phone','email','created_at')
    search_fields = ('name','phone','email')

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id','title','language','total_stock')
    search_fields = ('title','language')

@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = ('id','name','phone','address','created_at')
    search_fields = ('name','phone','address')

@admin.register(Distribution)
class DistributionAdmin(admin.ModelAdmin):
    list_display = ('id','volunteer','recipient','book','quantity','timestamp','created_by')
    list_filter = ('book','timestamp','volunteer')
    search_fields = ('volunteer__name','recipient__name','book__title')

@admin.register(RecipientReport)
class RecipientReportAdmin(admin.ModelAdmin):
    list_display = ('recipient','date','books_received','books_distributed')
    list_filter = ('date','recipient')
