from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from django.db.models import Q
from datetime import datetime, timedelta
from .models import Employee, Attendance
from .forms import UserForm, EmployeeForm, AttendanceForm, AttendanceFilterForm
from django.contrib.auth.models import User


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'attendance_app/login.html', {'error': 'Invalid credentials'})
    return render(request, 'attendance_app/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
def dashboard(request):
    total_employees = Employee.objects.filter(is_active=True).count()
    today = datetime.now().date()
    today_present = Attendance.objects.filter(date=today, status='Present').count()
    today_absent = Attendance.objects.filter(date=today, status='Absent').count()
    
    context = {
        'total_employees': total_employees,
        'today_present': today_present,
        'today_absent': today_absent,
    }
    return render(request, 'attendance_app/dashboard.html', context)


@login_required(login_url='login')
def employee_list(request):
    employees = Employee.objects.filter(is_active=True)
    search = request.GET.get('search', '')
    if search:
        employees = employees.filter(
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search) |
            Q(employee_id__icontains=search)
        )
    context = {'employees': employees, 'search': search}
    return render(request, 'attendance_app/employee_list.html', context)


@login_required(login_url='login')
def employee_create(request):
    if request.method == 'POST':
        user_form = UserForm(request.POST)
        emp_form = EmployeeForm(request.POST)
        if user_form.is_valid() and emp_form.is_valid():
            user = user_form.save(commit=False)
            if request.POST.get('password'):
                user.set_password(request.POST['password'])
            user.save()
            employee = emp_form.save(commit=False)
            employee.user = user
            employee.save()
            return redirect('employee_list')
    else:
        user_form = UserForm()
        emp_form = EmployeeForm()
    return render(request, 'attendance_app/employee_form.html', {'user_form': user_form, 'emp_form': emp_form})


@login_required(login_url='login')
def employee_edit(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=employee.user)
        emp_form = EmployeeForm(request.POST, instance=employee)
        if user_form.is_valid() and emp_form.is_valid():
            user_form.save()
            emp_form.save()
            return redirect('employee_list')
    else:
        user_form = UserForm(instance=employee.user)
        emp_form = EmployeeForm(instance=employee)
    return render(request, 'attendance_app/employee_form.html', {'user_form': user_form, 'emp_form': emp_form})


@login_required(login_url='login')
def attendance_list(request):
    attendances = Attendance.objects.all()
    filter_form = AttendanceFilterForm(request.GET)
    
    if filter_form.is_valid():
        if filter_form.cleaned_data.get('employee'):
            attendances = attendances.filter(employee=filter_form.cleaned_data['employee'])
        if filter_form.cleaned_data.get('status'):
            attendances = attendances.filter(status=filter_form.cleaned_data['status'])
        if filter_form.cleaned_data.get('from_date'):
            attendances = attendances.filter(date__gte=filter_form.cleaned_data['from_date'])
        if filter_form.cleaned_data.get('to_date'):
            attendances = attendances.filter(date__lte=filter_form.cleaned_data['to_date'])
    
    context = {'attendances': attendances, 'filter_form': filter_form}
    return render(request, 'attendance_app/attendance_list.html', context)


@login_required(login_url='login')
def attendance_create(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('attendance_list')
    else:
        form = AttendanceForm()
    return render(request, 'attendance_app/attendance_form.html', {'form': form})


@login_required(login_url='login')
def attendance_edit(request, pk):
    attendance = get_object_or_404(Attendance, pk=pk)
    if request.method == 'POST':
        form = AttendanceForm(request.POST, instance=attendance)
        if form.is_valid():
            form.save()
            return redirect('attendance_list')
    else:
        form = AttendanceForm(instance=attendance)
    return render(request, 'attendance_app/attendance_form.html', {'form': form})


@login_required(login_url='login')
def report(request):
    filter_form = AttendanceFilterForm(request.GET)
    attendances = Attendance.objects.all()
    
    if filter_form.is_valid():
        if filter_form.cleaned_data.get('employee'):
            attendances = attendances.filter(employee=filter_form.cleaned_data['employee'])
        if filter_form.cleaned_data.get('from_date'):
            attendances = attendances.filter(date__gte=filter_form.cleaned_data['from_date'])
        if filter_form.cleaned_data.get('to_date'):
            attendances = attendances.filter(date__lte=filter_form.cleaned_data['to_date'])
    
    context = {'attendances': attendances, 'filter_form': filter_form}
    return render(request, 'attendance_app/report.html', context)
