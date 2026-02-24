from functools import wraps
from django.core.cache import cache
from django.http import JsonResponse, HttpResponse


def _is_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def rate_limit(max_requests=5, window_seconds=300, prefix='rl', scope='ip'):
    """Decorator to rate-limit view calls.

    scope: 'ip' (default) or 'user'
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            # Build key
            if scope == 'user' and request.user.is_authenticated:
                key_id = f'user:{request.user.pk}'
            else:
                # by IP (X-Forwarded-For fallback to REMOTE_ADDR)
                ip = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR', 'unknown'))
                key_id = f'ip:{ip}'

            key = f"{prefix}:{key_id}:{view_func.__name__}"
            count = cache.get(key) or 0
            if count >= max_requests:
                if _is_ajax(request):
                    return JsonResponse({'success': False, 'errors': ['Too many attempts, please try later.']}, status=429)
                return HttpResponse('Too many attempts, please try later.', status=429)

            # increment
            # Use add to set initial value with timeout
            if not cache.get(key):
                cache.add(key, 1, timeout=window_seconds)
            else:
                cache.incr(key)

            return view_func(request, *args, **kwargs)

        return _wrapped
    return decorator
