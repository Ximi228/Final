from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

LEVEL_CHOICES = [
    ('beginner', 'Новичок'),
    ('intermediate', 'Средний'),
    ('advanced', 'Продвинутый'),
]

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return self.name

class Course(models.Model):
    title = models.CharField(max_length=200)
    cover = models.ImageField(upload_to='covers/', blank=True, null=True)
    short_desc = models.TextField(max_length=500)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner')
    created_at = models.DateTimeField(auto_now_add=True)
    views = models.PositiveIntegerField(default=0)

    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='courses')

    def __str__(self):
        return self.title

    def avg_rating(self):
        agg = self.reviews.filter(status='published').aggregate(models.Avg('rating'))
        return round(agg['rating__avg'] or 0, 2)

    def reviews_count(self):
        return self.reviews.filter(status='published').count()

class Review(models.Model):
    STATUS_CHOICES = [('pending','Ожидает'), ('published','Опубликовано')]
    course = models.ForeignKey(Course, related_name='reviews', on_delete=models.CASCADE)
    author = models.ForeignKey(User, related_name='reviews', on_delete=models.CASCADE)
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.TextField()
    attachment = models.FileField(upload_to='review_attachments/', blank=True, null=True)  # фото/видео
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    class Meta:
        unique_together = ('course','author')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.course.title} — {self.author.username} ({self.rating})'

    def likes_count(self):
        return self.likes.count()

class ReviewLike(models.Model):
    review = models.ForeignKey(Review, related_name='likes', on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('review','user')

    def __str__(self):
        return f'Like by {self.user} on {self.review_id}'

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user','course')

    def __str__(self):
        return f'{self.user} ♥ {self.course}'

class FAQ(models.Model):
    course = models.ForeignKey(Course, related_name='faqs', on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    question = models.TextField()
    answer = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Q: {self.question[:30]}...'
