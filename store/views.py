from django.http import HttpResponse
from django.shortcuts import render

from store.forms import ProductReviewForm

from .models import Cart, Product, CartItem, Order, OrderItem, ProductReviewImage
from django.contrib.auth.decorators import login_required   
from django.shortcuts import get_object_or_404, redirect

from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout



# Create your views here.
# Home view - shows featured or latest products
def home(request):
    products = Product.objects.all()[:4]  # Example: latest 4
    return render(request, 'store/home.html', {'products': products})

# Product listing
def product_list(request):
    query = request.GET.get('q')
    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.all()
    return render(request, 'store/product_list.html', {'products': products})

# Product details
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = product.reviews.all() 
    form = ProductReviewForm()
    return render(request, 'store/product_detail.html', {'product': product, 'form': form, 'reviews': reviews})

#User reviews
@login_required
def product_review(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductReviewForm(request.POST)
        images = request.FILES.getlist('images')
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            for image in images:
                if image.size <= 5 * 1024 * 1024:  # Limit image size to 5MB
                    review_image = ProductReviewImage.objects.create(review=review, image=image)
                    print("Saved image:", review_image.image.url)
                else:
                    return HttpResponse("Image size exceeds 5MB limit.", status=400)
    return redirect('product_detail', pk=pk)
        

# Add to cart
@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    user_cart, created_cart = Cart.objects.get_or_create(user=request.user)
    if created_cart:
        user_cart.save()
    cart_item, created = CartItem.objects.get_or_create(cart=user_cart, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('cart')

# Cart page
@login_required
def cart(request):
    cart = Cart.objects.filter(user=request.user)
    cart_items = CartItem.objects.filter(cart__in=cart)
    total = sum(item.product.price * item.quantity for item in cart_items)
    return render(request, 'store/cart.html', {'cart_items': cart_items, 'total': total})

# Checkout
@login_required
def checkout(request):
    cart = Cart.objects.filter(user=request.user)
    cart_items = CartItem.objects.filter(cart__in=cart)
    if request.method == 'POST':
        total = sum(item.product.price * item.quantity for item in cart_items)
        order = Order.objects.create(user=request.user, total_amount=total)
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                price=item.product.price,
                product=item.product,
                quantity=item.quantity
            )
        cart_items.delete()
        return redirect('orders')
    total = sum(item.product.price * item.quantity for item in cart_items)
    return render(request, 'store/checkout.html', {'cart_items': cart_items, 'total': total})

# My Orders
@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/orders.html', {'orders': orders})

# Profile page
@login_required
def profile(request):
    return render(request, 'store/profile.html', {'user': request.user})

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # log in after successful signup
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'store/signup.html', {'form': form})
