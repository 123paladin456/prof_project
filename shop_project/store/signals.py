from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from .models import Cart, CartItem

@receiver(user_logged_in)
def merge_carts_on_login(sender, request, user, **kwargs):
    session_cart_id = request.session.get('cart_id')
    if session_cart_id:
        try:
            session_cart = Cart.objects.get(id=session_cart_id)
            user_cart, created = Cart.objects.get_or_create(user=user)

            if session_cart != user_cart:
                for item in session_cart.cartitem_set.all():
                    cart_item, created = CartItem.objects.get_or_create(cart=user_cart, product=item.product)
                    if not created:
                        cart_item.quantity += item.quantity
                    cart_item.save()
                session_cart.delete()
                if 'cart_id' in request.session:
                    del request.session['cart_id']
        except Cart.DoesNotExist:
            pass
