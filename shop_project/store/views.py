from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Product, Category, Cart, CartItem, Order, OrderItem
from .filters import ProductFilter
from .forms import OrderForm


from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Product, Category, Cart, CartItem, Order, OrderItem
from .filters import ProductFilter
from .forms import OrderForm


def _get_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        if 'cart_id' in request.session:
            session_cart = Cart.objects.get(id=request.session['cart_id'])
            for item in session_cart.cartitem_set.all():
                cart_item, created = CartItem.objects.get_or_create(cart=cart, product=item.product)
                if not created:
                    cart_item.quantity += item.quantity
                cart_item.save()
            session_cart.delete()
            del request.session['cart_id']
    else:
        cart_id = request.session.get('cart_id')
        if cart_id:
            cart = get_object_or_404(Cart, id=cart_id)
        else:
            cart = Cart.objects.create()
            request.session['cart_id'] = cart.id
    return cart


from django.db.models import Q

def home(request):
    products = Product.objects.filter(available=True)
    categories = Category.objects.all()

    query = request.GET.get('q')
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))

    product_filter = ProductFilter(request.GET, queryset=products)
    cart = _get_cart(request)

    context = {
        'products': product_filter.qs,
        'categories': categories,
        'filter': product_filter,
        'cart': cart
    }
    return render(request, 'store/home.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    cart = _get_cart(request)
    context = {
        'product': product,
        'cart': cart
    }
    return render(request, 'store/product_detail.html', context)


from django.contrib.auth.decorators import login_required

def add_to_cart(request, slug):
    product = get_object_or_404(Product, slug=slug)
    cart = _get_cart(request)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'cart_count': cart.cartitem_set.count()})
    return redirect('home')





# ... существующие views (home, product_detail, add_to_cart) ...

def cart_view(request):
    cart = _get_cart(request)

    context = {
        'cart': cart,
        'cart_items': cart.cartitem_set.all(),
        'total_price': sum(item.product.price * item.quantity for item in cart.cartitem_set.all())
    }
    return render(request, 'store/cart.html', context)


def update_cart(request):
    if request.method == 'POST':
        cart = _get_cart(request)
        item_id = request.POST.get('item_id')
        action = request.POST.get('action')

        try:
            cart_item = CartItem.objects.get(id=item_id, cart=cart)
            if action == 'increment':
                cart_item.quantity += 1
                cart_item.save()
            elif action == 'decrement' and cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
            elif action == 'remove':
                cart_item.delete()

            total_price = sum(item.product.price * item.quantity for item in cart.cartitem_set.all())
            cart_count = cart.cartitem_set.count()

            return JsonResponse({
                'cart_count': cart_count,
                'total_price': float(total_price),
                'item_quantity': cart_item.quantity if action != 'remove' else 0,
                'item_total': float(cart_item.product.price * cart_item.quantity) if action != 'remove' else 0,
            })
        except CartItem.DoesNotExist:
            return JsonResponse({'error': 'Item not found'}, status=400)

    return JsonResponse({'error': 'Invalid request'}, status=400)

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout

def custom_logout(request):
    next_page = request.GET.get('next', '/')
    logout(request)
    return redirect(next_page)

def logout_view(request):
    next_page = request.GET.get('next', '/')
    logout(request)
    return redirect(next_page)

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            _get_cart(request) # Merge session cart with user cart
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def checkout(request):
    cart = _get_cart(request)
    if not request.user.is_authenticated:
        return redirect('error')

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            for item in cart.cartitem_set.all():
                OrderItem.objects.create(order=order, product=item.product, price=item.product.price, quantity=item.quantity)
            cart.cartitem_set.all().delete()
            request.session['cart_id'] = None
            return render(request, 'store/order_created.html', {'order': order})
    else:
        form = OrderForm()
    context = {
        'cart': cart,
        'form': form,
        'cart_items': cart.cartitem_set.all(),
        'total_price': sum(item.product.price * item.quantity for item in cart.cartitem_set.all())
    }
    return render(request, 'store/checkout.html', context)

def error_view(request):
    return render(request, 'store/error.html')
