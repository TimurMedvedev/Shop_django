from django.shortcuts import render,redirect, get_object_or_404
from django.views.decorators.http import require_POST
from main.models import Product
from .cart import Cart
from .forms import CartAddProductForm
import json
from django.http import JsonResponse

@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    form = CartAddProductForm(request.POST)

    if form.is_valid():
        cd = form.cleaned_data
        cart.add(product=product,
                 quantity=cd['quantity'],
                 override_quantity=cd['override'])
        
    return redirect('cart:cart_detail')

@require_POST
def cart_remove(request, product_id):
    cart=Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect('cart:cart_detail')

def cart_detail(request):
    cart = Cart(request)
    for item in cart:
        item['update_quantity_form'] = CartAddProductForm(initial={
            'quantity':item['quantity'],
            'override':True,
        })
    return render(request, 'cart/cart_detail.html', {'cart':cart})

@require_POST
def cart_add_ajax(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    
    # Пытаемся получить данные из JSON
    try:
        data = json.loads(request.body)
        quantity = int(data.get('quantity', 1))
        override = data.get('override', False)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({'success': False, 'error': 'Invalid data'}, status=400)
    
    # Валидируем количество
    if quantity < 1 or quantity > 20:
        return JsonResponse({'success': False, 'error': 'Quantity out of range'}, status=400)
    
    # Добавляем в корзину
    cart.add(product=product, quantity=quantity, override_quantity=override)
    
    return JsonResponse({
        'success': True,
        'cart_total_items': len(cart),
        'cart_total_price': str(cart.get_total_price()),
    })