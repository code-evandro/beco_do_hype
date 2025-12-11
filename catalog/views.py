from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from .models import Product, Category, Size

def home(request):
    # Monta os dicionários que seu home.html espera
    new_qs = Product.objects.filter(active=True).prefetch_related('images')[:8]
    top_qs = Product.objects.filter(active=True).prefetch_related('images')[8:16]

    def to_card(p: Product):
        img = None
        cover = p.images.order_by('-is_cover', 'id').first()
        if cover and cover.image:
            img = cover.image.url
        else:
            img = '/static/catalog/img/placeholder-1x1.png'

        discount = None
        if p.old_price and p.price is not None and p.price < p.old_price:
            try:
                pct = 100 * (float(p.old_price) - float(p.price)) / float(p.old_price)
                discount = f"{int(round(pct, 0))}%"
            except Exception:
                discount = None

        return {
            "name": p.name,
            "price": p.price,
            "old_price": p.old_price,
            "img": img,
            "discount": discount,
        }

    new_arrivals = [to_card(p) for p in new_qs]
    top_selling = [to_card(p) for p in top_qs]

    return render(request, "catalog/home.html", {
        "new_arrivals": new_arrivals,
        "top_selling": top_selling,
    })

def product_list(request):
    qs = Product.objects.filter(active=True).prefetch_related("images", "sizes", "category")

    category_slug = request.GET.get('c') or None
    size_label    = request.GET.get('s') or None
    order         = request.GET.get('o') or None
    min_price     = request.GET.get('min') or None
    max_price     = request.GET.get('max') or None

    current_category = None
    if category_slug:
        current_category = get_object_or_404(Category, slug=category_slug)
        qs = qs.filter(category=current_category)

    if size_label:
        qs = qs.filter(sizes__label=size_label)

    if min_price:
        try:
            qs = qs.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            qs = qs.filter(price__lte=float(max_price))
        except ValueError:
            pass

    order_map = {
        'new': '-created_at',
        'price_asc': 'price',
        'price_desc': '-price',
        'name': 'name',
    }
    if order in order_map:
        qs = qs.order_by(order_map[order])

    paginator = Paginator(qs, 12)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)

    return render(request, "catalog/product_list.html", {
        "products": products,
        "categories": Category.objects.all(),
        "sizes": Size.objects.all(),
        "current_category": current_category,
        "order": order,
        "size_label": size_label,
        "min_price": min_price,
        "max_price": max_price,
    })

def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.prefetch_related('images', 'sizes', 'category'),
        slug=slug, active=True
    )
    return render(request, "catalog/product_detail.html", {"product": product})
