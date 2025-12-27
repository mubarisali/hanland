from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import *
from .models import BlogPost
from django.db.models import F
from django.db.models import Q
from django.db.models import Value
from django.db.models.functions import Cast


# Create your views here.
def home(request):
    return render(request, 'main/home.html')

def about(request):
    return render(request, 'main/about.html')

def agent(request):
    return render(request, 'main/agent.html')

def buy(request):
    return render(request, 'main/buy.html')

def blog(request):
    """View for displaying all blog posts"""
    # Get all blog posts ordered by newest first
    blog_posts = BlogPost.objects.all().order_by('-published_at')
    
    # Get featured post (most recent or most viewed)
    featured_post = blog_posts.first() if blog_posts.exists() else None
    
    # Get remaining posts for grid (exclude featured)
    if featured_post:
        grid_posts = blog_posts.exclude(pk=featured_post.pk)
    else:
        grid_posts = blog_posts
    
    # Get unique categories (you can create a Category model later if needed)
    categories = ['All', 'Investment', 'Off-Plan', 'Legal', 'Lifestyle', 'Guide']
    
    context = {
        'featured_post': featured_post,
        'blog_posts': grid_posts,
        'categories': categories,
    }
    return render(request, 'main/blog.html', context)

def exchange(request):
    return render(request, 'main/exchange.html')

def luxury(request):
    # Filter properties with low_price > 7,000,000 AED
    luxury_properties = Property.objects.select_related(
        'city', 'district', 'developer'
    ).prefetch_related(
        'property_images'
    ).filter(
        low_price__gt=7000000  # Greater than 7 million AED
    ).order_by('-low_price')  # Order by highest price first
    
    # Pagination - 6 luxury properties per page
    paginator = Paginator(luxury_properties, 6)
    page_number = request.GET.get('page')
    properties = paginator.get_page(page_number)
    
    context = {
        'properties': properties
    }
    return render(request, 'main/luxury.html', context)

def mortgage(request):
    return render(request, 'main/mortgage.html')

def offplan(request):
    properties_list = Property.objects.select_related(
        'city', 'district', 'developer', 'sales_status'
    ).filter(
        property_status__name__iexact='off plan'
    ).order_by('-created_at')
    
    # Pagination - 8 properties per page
    paginator = Paginator(properties_list, 8)
    page_number = request.GET.get('page')
    properties = paginator.get_page(page_number)
    
    context = {
        'properties': properties
    }
    return render(request, 'main/offplan.html', context)

def rent(request):
    return render(request, 'main/rent.html')

def property_detail(request, slug):
    property_obj = get_object_or_404(Property, slug=slug)
    
    similar_properties = Property.objects.filter(
        property_type=property_obj.property_type
    ).exclude(pk=property_obj.pk)[:3]
    
    nearby_places = [
        {'type': 'School', 'name': 'Dubai International School', 'distance': '5 min'},
        {'type': 'Mall', 'name': 'Dubai Mall', 'distance': '10 min'},
        {'type': 'Hospital', 'name': 'City Hospital', 'distance': '8 min'},
        {'type': 'Metro', 'name': 'Metro Station', 'distance': '3 min'},
    ]

    if not property_obj:
        return render(request, "404.html", status=404)

    # -------------------------------------
    # Parse latitude, longitude
    # -------------------------------------
    if property_obj.address:
        try:
            lat, lng = [coord.strip() for coord in property_obj.address.split(",")]
        except:
            lat, lng = None, None
    else:
        lat, lng = None, None   

    bedroom_counts = (
       property_obj.grouped_apartments
        .values_list('rooms', flat=True)
        .distinct()
    )     
    context = {
        'property': property_obj,
        'similar_properties': similar_properties,
        'nearby_places': nearby_places,
        "lat": lat,
        "lng": lng,
        'bedroom_counts': bedroom_counts,
    }
    
    return render(request, 'main/property_detail.html', context)

def allproperty(request):
    """
    View for displaying all properties with filtering and pagination
    """
    # Get all properties with related data
    properties = Property.objects.select_related(
        'city', 'district', 'developer', 'property_type', 'property_status', 'sales_status'
    ).prefetch_related('property_images', 'facilities', 'grouped_apartments', 'payment_plans')
    
    # Get filter parameters from GET request
    search = request.GET.get('search', '').strip()
    property_type = request.GET.get('property_type', '')
    category = request.GET.get('category', '')  # NEW: category filter
    city_slug = request.GET.get('city', '')
    district_id = request.GET.get('district', '')
    developer_slug = request.GET.get('developer', '')
    beds = request.GET.get('beds', '')
    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    area_min = request.GET.get('area_min', '')
    status = request.GET.get('status', '')
    sort = request.GET.get('sort', 'newest')
    
    # Apply filters
    if search:
        properties = properties.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(address__icontains=search) |
            Q(address_text__icontains=search) |
            Q(city__name__icontains=search) |
            Q(district__name__icontains=search) |
            Q(developer__name__icontains=search)
        )
    
    if property_type:
        properties = properties.filter(property_type__name__iexact=property_type)
    
    # NEW: Filter by category (Villa, Apartment, Townhouse, etc.)
    if category:
        properties = properties.filter(
            Q(grouped_apartments__unit_type__icontains=category) |
            Q(property_type__name__icontains=category)
        ).distinct()
    
    if city_slug:
        properties = properties.filter(city__slug=city_slug)
    
    if district_id:
        properties = properties.filter(district_id=district_id)
    
    if developer_slug:
        properties = properties.filter(developer__slug=developer_slug)
    
    if beds:
        # Filter by grouped apartments rooms
        if beds == '5':
            properties = properties.filter(
                grouped_apartments__rooms__icontains='5'
            ).distinct() | properties.filter(
                grouped_apartments__rooms__icontains='6'
            ).distinct() | properties.filter(
                grouped_apartments__rooms__icontains='7'
            ).distinct()
        else:
            properties = properties.filter(
                grouped_apartments__rooms__icontains=beds
            ).distinct()
    
    if price_min:
        try:
            min_price = int(price_min)
            properties = properties.filter(low_price__gte=min_price)
        except ValueError:
            pass
    
    if price_max:
        try:
            max_price = int(price_max)
            properties = properties.filter(low_price__lte=max_price)
        except ValueError:
            pass
    
    if area_min:
        try:
            min_area = int(area_min)
            properties = properties.filter(min_area__gte=min_area)
        except ValueError:
            pass
    
    if status:
        properties = properties.filter(property_status__name__iexact=status)
    
    # Apply sorting
    if sort == 'price_low':
        properties = properties.order_by('low_price')
    elif sort == 'price_high':
        properties = properties.order_by('-low_price')
    elif sort == 'area_high':
        properties = properties.order_by('-min_area')
    elif sort == 'area_low':
        properties = properties.order_by('min_area')
    else:  # newest (default)
        properties = properties.order_by('-created_at')
    
    # Count active filters
    active_filters_count = sum([
        bool(search),
        bool(property_type),
        bool(category),  # NEW
        bool(city_slug),
        bool(district_id),
        bool(developer_slug),
        bool(beds),
        bool(price_min),
        bool(price_max),
        bool(area_min),
        bool(status)
    ])
    
    # Pagination
    page = request.GET.get('page', 1)
    paginator = Paginator(properties, 12)  # 12 properties per page
    
    try:
        properties_page = paginator.page(page)
    except PageNotAnInteger:
        properties_page = paginator.page(1)
    except EmptyPage:
        properties_page = paginator.page(paginator.num_pages)
    
    # Get filter options
    cities = City.objects.all().order_by('name')
    districts = District.objects.all().order_by('name')
    developers = Developer.objects.all().order_by('name')
    property_types = PropertyType.objects.all().order_by('name')
    property_statuses = PropertyStatus.objects.all().order_by('name')
    
    # Get view mode from request or default to grid
    view_mode = request.GET.get('view', 'grid')
    
    context = {
        'properties': properties_page,
        'cities': cities,
        'districts': districts,
        'developers': developers,
        'property_types': property_types,
        'property_statuses': property_statuses,
        'active_filters_count': active_filters_count,
        'view_mode': view_mode,
        'total_count': paginator.count,
        'current_category': category,  # NEW: pass current category to template
    }
    
    return render(request, 'main/allproperty.html', context)


def blog_detail(request, slug):
    """View for displaying individual blog post"""
    blog_post = get_object_or_404(BlogPost, slug=slug)
    
    # Increment views count
    BlogPost.objects.filter(pk=blog_post.pk).update(views=F('views') + 1)
    blog_post.refresh_from_db()
    
    # Get related posts (exclude current post)
    related_posts = BlogPost.objects.exclude(pk=blog_post.pk).order_by('-published_at')[:3]
    
    # Get all categories
    categories = ['Investment', 'Off-Plan', 'Legal', 'Lifestyle', 'Guide']
    
    # Get recent posts for sidebar
    recent_posts = BlogPost.objects.exclude(pk=blog_post.pk).order_by('-published_at')[:3]
    
    context = {
        'blog': blog_post,
        'related_posts': related_posts,
        'categories': categories,
        'recent_posts': recent_posts,
    }
    
    return render(request, 'main/blog_detail.html', context)