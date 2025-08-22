from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count, Avg, F, Q
from django.http import HttpResponseForbidden
from .models import Course, Review, ReviewLike, Favorite, FAQ, Category
from .forms import ReviewForm, FAQForm, CourseForm

def course_list(request):
    q = request.GET.get('q','').strip()
    category_id = request.GET.get('category')
    level = request.GET.get('level')
    sort = request.GET.get('sort','-rating')

    courses = Course.objects.all().annotate(
        rating=Avg('reviews__rating', filter=Q(reviews__status='published')),
        reviews_count=Count('reviews', filter=Q(reviews__status='published'))
    )

    if q:
        courses = courses.filter(title__icontains=q)
    if category_id:
        courses = courses.filter(category_id=category_id)
    if level:
        courses = courses.filter(level=level)

    if sort == 'price':
        courses = courses.order_by('price')
    elif sort == '-price':
        courses = courses.order_by('-price')
    elif sort == 'popularity':
        courses = courses.order_by('-views')
    else:  # rating
        courses = courses.order_by('-rating', '-reviews_count')

    categories = Category.objects.all()
    return render(request, 'reviews/course_list.html', {
        'courses': courses,
        'categories': categories,
        'q': q,
        'category_id': int(category_id) if category_id else None,
        'level': level,
        'sort': sort,
    })

def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    Course.objects.filter(pk=pk).update(views=F('views')+1)  # счётчик просмотров
    course.refresh_from_db()
    reviews = course.reviews.filter(status='published').select_related('author')
    review_form = ReviewForm()
    faq_form = FAQForm()
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, course=course).exists()
    return render(request, 'reviews/course_detail.html', {
        'course': course,
        'reviews': reviews,
        'review_form': review_form,
        'faq_form': faq_form,
        'is_favorite': is_favorite,
    })

@login_required
def add_review(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if Review.objects.filter(course=course, author=request.user).exists():
        return HttpResponseForbidden("Вы уже оставляли отзыв к этому курсу.")
    if request.method == 'POST':
        form = ReviewForm(request.POST, request.FILES)
        if form.is_valid():
            review = form.save(commit=False)
            review.course = course
            review.author = request.user
            # Отзыв уходит на модерацию
            review.status = 'pending'
            review.save()
    return redirect('course_detail', pk=pk)

@login_required
def like_review(request, pk):
    review = get_object_or_404(Review, pk=pk, status='published')
    ReviewLike.objects.get_or_create(review=review, user=request.user)
    return redirect('course_detail', pk=review.course_id)

@login_required
def toggle_favorite(request, pk):
    course = get_object_or_404(Course, pk=pk)
    fav, created = Favorite.objects.get_or_create(user=request.user, course=course)
    if not created:
        fav.delete()
    return redirect('course_detail', pk=pk)

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('course_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def my_favorites(request):
    fav_courses = Course.objects.filter(favorite__user=request.user).annotate(
        rating=Avg('reviews__rating', filter=Q(reviews__status='published')),
        reviews_count=Count('reviews', filter=Q(reviews__status='published'))
    )
    return render(request, 'reviews/my_favorites.html', {'courses': fav_courses})

@login_required
def add_faq(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == 'POST':
        form = FAQForm(request.POST)
        if form.is_valid():
            faq = form.save(commit=False)
            faq.course = course
            faq.author = request.user
            faq.save()
    return redirect('course_detail', pk=course_id)

@login_required
def answer_faq(request, faq_id):
    faq = get_object_or_404(FAQ, pk=faq_id)
    course = faq.course
    # Разрешим отвечать автору курса или админам
    if not (request.user.is_staff or course.author_id == request.user.id):
        return HttpResponseForbidden("Только автор курса или админ могут отвечать.")
    if request.method == 'POST':
        faq.answer = request.POST.get('answer','').strip()
        faq.save()
    return redirect('course_detail', pk=course.id)

@login_required
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.author = request.user
            course.save()
            return redirect('course_detail', pk=course.pk)
    else:
        form = CourseForm()
    return render(request, 'reviews/course_create.html', {'form': form})

def compare(request):
    a = request.GET.get('a')
    b = request.GET.get('b')
    courses = Course.objects.filter(pk__in=[a,b]).annotate(
        rating=Avg('reviews__rating', filter=Q(reviews__status='published')),
        reviews_count=Count('reviews', filter=Q(reviews__status='published'))
    )
    return render(request, 'reviews/compare.html', {'courses': courses})
