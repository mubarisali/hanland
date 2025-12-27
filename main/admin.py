from django.contrib import admin
from django import forms
from .models import *
# Register your models here.


class BlogPostAdminForm(forms.ModelForm):
    content = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 25,
            'cols': 100,
            'style': 'font-family: monospace; font-size: 13px;'
        }),
        help_text='Use HTML: &lt;h2&gt;Title&lt;/h2&gt;, &lt;p&gt;text&lt;/p&gt;, &lt;blockquote&gt;quote&lt;/blockquote&gt;'
    )
    
    class Meta:
        model = BlogPost
        fields = '__all__'

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    form = BlogPostAdminForm
    list_display = ['title', 'author', 'views', 'published_at']
    list_filter = ['published_at', 'author']
    search_fields = ['title', 'content']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'published_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'author')
        }),
        ('Content', {
            'fields': ('excerpt', 'content', 'featured_image')
        }),
        ('Statistics', {
            'fields': ('views', 'published_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('views', 'published_at', 'updated_at')