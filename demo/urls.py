from django.urls import path
from . import views

app_name = 'demo'

urlpatterns = [
    path('', views.index, name='index'), #for admin pannel
    path('login/', views.user_login, name='login'),# for login page
    path('logout/', views.user_logout, name='logout'),#for logout page
    path('signup/', views.recipient_signup, name='recipient_signup'),#for signup page
    path('volunteers/', views.volunteer_list_create, name='volunteer_list_create'),#for volunteer page
    path('books/', views.book_list_create, name='book_list_create'),#for book page
    path('recipients/', views.recipient_list_create, name='recipient_list_create'),#for recipient page
    path('recipient/report/', views.recipient_report, name='recipient_report'),#for recipient report
    path('distributions/', views.distribution_list, name='distribution_list'),#for distribution history
    path('distribute/',views.distribution_create, name='distribution_create'),#for distribute page

    path('print-receipt/', views.print_receipt, name='print_receipt'),
]
