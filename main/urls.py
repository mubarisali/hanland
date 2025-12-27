from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
     path('', views.home, name='home'),
     path('about/', views.about, name='about'),
     path('agent/', views.agent, name='agent'),
     path('blog/', views.blog, name='blog'),
     path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
     path('buy/', views.buy, name='buy'),
     path('exchange/', views.exchange, name='exchange'),
     path('luxury/', views.luxury, name='luxury'),
     path('mortgage/', views.mortgage, name='mortgage'),
     path('offplan/', views.offplan, name='offplan'),
     path('rent/', views.rent, name='rent'),
     path('property/<slug:slug>/', views.property_detail, name='property_detail'),
     path('allproperty/', views.allproperty, name='allproperty'),


    
]   