from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Category, Product
from cart.forms import CartAddProductForm

def product_list(request, category_slug=None):
    categories = Category.objects.all()
    products = Product.objects.filter(available=True)

    category = None
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    
    sort_param = request.GET.get('sort')
    sort_options = {
        'name_asc': 'name',           
        'name_desc': '-name',         
        'price_asc': 'price',         
        'price_desc': '-price',       
    }
    if sort_param in sort_options:
        products = products.order_by(sort_options[sort_param])
    else:
        products = products.order_by('name')
    
    paginator = Paginator(products, 6) 
    page = request.GET.get('page')
    
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)
    
    return render(request, 'main/product/list.html', {
        'categories': categories,
        'category': category,
        'products': products,
        'sort': sort_param,
    })

def product_detail(request, id, slug):
    product = get_object_or_404(Product, id=id, slug=slug, available=True)
    related_products = Product.objects.filter(category=product.category,
                                             available=True).exclude(id=product.id)[:4]
    
    cart_product_form = CartAddProductForm()
    
    return render(request, 'main/product/detail.html', {
        'product': product,
        'related_products': related_products,
        'form': cart_product_form,
    })