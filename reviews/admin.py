from django.contrib import admin
from .models import Category, Course, Review, ReviewLike, Favorite, FAQ

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id','name')
    search_fields = ('name',)

class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('id','title','category','level','price','views')
    search_fields = ('title',)
    list_filter = ('category','level')
    inlines = [ReviewInline]

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id','course','author','rating','status','created_at')
    list_filter = ('status','rating')
    search_fields = ('text',)
    actions = ['publish']

    def publish(self, request, queryset):
        queryset.update(status='published')

admin.site.register(ReviewLike)
admin.site.register(Favorite)
admin.site.register(FAQ)
