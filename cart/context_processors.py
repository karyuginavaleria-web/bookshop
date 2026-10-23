from .cart import Cart


def cart(request):
    """Количество книг в корзине для шапки сайта."""
    return {"cart_count": len(Cart(request))}