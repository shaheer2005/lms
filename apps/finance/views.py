from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from .models import StudentFee, ScholarshipApplication, Payment


@login_required
def admin_finance_dashboard(request):
    # Only admin allowed
    if not request.user.is_staff:
        return HttpResponseForbidden("Admins only")

    fees = StudentFee.objects.select_related("student", "student__user")
    scholarships = ScholarshipApplication.objects.filter(status="pending")

    context = {
        "fees": fees,
        "scholarships": scholarships,
    }
    return render(request, "finance/admin_finance_dashboard.html", context)


@login_required
def approve_scholarship(request, pk):
    if not request.user.is_staff:
        return HttpResponseForbidden("Admins only")

    scholarship = get_object_or_404(ScholarshipApplication, pk=pk)

    # Only approve pending scholarships
    if scholarship.status != "pending":
        return redirect("admin_finance")

    # Apply discount to student fee
    try:
        fee = StudentFee.objects.get(student=scholarship.student)
        discount_amount = (fee.total_fee * scholarship.discount_percentage) // 100
        fee.total_fee -= discount_amount
        fee.save()
    except StudentFee.DoesNotExist:
        pass  # Continue even if fee doesn't exist

    scholarship.status = "approved"
    scholarship.reviewed_by = request.user
    scholarship.save()

    return redirect("admin_finance")



@login_required
def reject_scholarship(request, pk):
    if not request.user.is_staff:
        return HttpResponseForbidden("Admins only")

    scholarship = get_object_or_404(ScholarshipApplication, pk=pk)
    scholarship.status = "rejected"
    scholarship.reviewed_by = request.user
    scholarship.save()

    return redirect("admin_finance")


@login_required
def student_finance_dashboard(request):
    # Ensure student (support either related_name)
    student = getattr(request.user, 'studentprofile', getattr(request.user, 'student_profile', None))
    if not student:
        return HttpResponseForbidden("Students only")

    fee = StudentFee.objects.filter(student=student).first()
    scholarships = ScholarshipApplication.objects.filter(student=student)

    context = {
        "fee": fee,
        "scholarships": scholarships,
    }
    return render(request, "finance/student_finance_dashboard.html", context)


@login_required
def apply_scholarship(request):
    # Support either related_name
    student = getattr(request.user, 'studentprofile', getattr(request.user, 'student_profile', None))
    if not student:
        return HttpResponseForbidden("Students only")

    # Check if student already has a pending scholarship
    pending_scholarship = ScholarshipApplication.objects.filter(
        student=student,
        status="pending"
    ).exists()

    if request.method == "POST":
        # Prevent duplicate pending applications
        if pending_scholarship:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': ['You already have a pending scholarship application.']}, status=400)
            context = {
                "error": "You already have a pending scholarship application.",
            }
            return render(request, "finance/apply_scholarship.html", context)

        reason = request.POST.get("reason", "").strip()
        discount_str = request.POST.get("discount_percentage", "").strip()

        # Validate inputs
        errors = []
        if not reason:
            errors.append("Please provide a reason for scholarship.")

        try:
            discount = int(discount_str)
            if discount < 1 or discount > 100:
                errors.append("Please enter a valid discount percentage (1-100).")
        except (ValueError, TypeError):
            errors.append("Please enter a valid discount percentage (1-100).")

        if errors:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': errors}, status=400)
            context = {
                "error": errors[0],
                "pending_scholarship": pending_scholarship,
            }
            return render(request, "finance/apply_scholarship.html", context)

        # Create scholarship application
        ScholarshipApplication.objects.create(
            student=student,
            reason=reason,
            discount_percentage=discount,
            status="pending"
        )

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': 'Your scholarship application has been submitted successfully.'})

        context = {
            "success": "Your scholarship application has been submitted successfully.",
        }
        return render(request, "finance/apply_scholarship.html", context)

    context = {
        "pending_scholarship": pending_scholarship,
    }
    return render(request, "finance/apply_scholarship.html", context)

from apps.accounts.ratelimit import rate_limit

@login_required
@rate_limit(max_requests=3, window_seconds=60, prefix='make-payment', scope='user')
def make_payment(request):
    # Support either related_name 'studentprofile' or 'student_profile'
    student = getattr(request.user, 'studentprofile', getattr(request.user, 'student_profile', None))
    if not student:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'errors': ['Students only']}, status=403)
        return HttpResponseForbidden("Students only")
    fee = StudentFee.objects.get(student=student)

    if request.method == "POST":
        try:
            amount = int(request.POST.get("amount"))
        except (TypeError, ValueError):
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': ['Invalid amount']}, status=400)
            return HttpResponseForbidden("Invalid payment amount")

        # Safety checks
        if amount <= 0 or amount > fee.pending_amount:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': ['Invalid payment amount']}, status=400)
            return HttpResponseForbidden("Invalid payment amount")

        # Create payment record
        Payment.objects.create(
            student=student,
            amount=amount,
            method="online",
            status="success"
        )

        # Update fee
        fee.paid_amount += amount
        fee.save()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': 'Payment successful', 'pending_amount': fee.pending_amount})

        return redirect("student_finance")

    return render(request, "finance/make_payment.html", {
        "fee": fee
    })
