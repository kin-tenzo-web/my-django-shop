# products/views.py
from django.shortcuts import render, get_object_or_404
from .models import Product

def product_list(request):
    products = Product.objects.filter(is_active=True)
    return render(request, 'product_list.html', {'products': products})

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    
    # Добавляем абсолютный URL фото
    image_url = None
    if product.image:
        image_url = request.build_absolute_uri(product.image.url)
    
    return render(request, 'product_detail.html', {
        'product': product,
        'image_url': image_url  # ← передаём в шаблон
    })