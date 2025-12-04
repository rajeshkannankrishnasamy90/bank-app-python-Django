from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('deposit/', views.deposit_view, name='deposit'),
    path('withdraw/', views.withdraw_view, name='withdraw'),
    path('tools/', views.tools_menu, name='tools_menu'),
        path('tools/loan-estimate/', views.tool_loan_estimate, name='tool_loan_estimate'),
        path('tools/train-model/', views.train_model_view, name='train_model'),
    path('tools/emi/', views.tool_emi, name='tool_emi'),
    path('tools/sip/', views.tool_sip, name='tool_sip'),
    path('tools/fd/', views.tool_fd, name='tool_fd'),
    path('tools/rd/', views.tool_rd, name='tool_rd'),
    path('tools/retire/', views.tool_retire, name='tool_retire'),
    path('tools/home_loan/', views.tool_home_loan, name='tool_home_loan'),
    path('tools/cc/', views.tool_cc, name='tool_cc'),
    path('tools/tax/', views.tool_tax, name='tool_tax'),
    path('tools/budget/', views.tool_budget, name='tool_budget'),
    path('tools/networth/', views.tool_networth, name='tool_networth'),
]
