"""Product discovery, Q&A, recommendations, gifting and cart/wishlist tools."""
import re
from collections import Counter
from decimal import Decimal

from django.db.models import Sum
from langchain.tools import tool

from catalog.models import Category, Product, ProductVariant
from orders.models import OrderItem

from ..context import ChatContext, to_json

# Categories that group everything — not useful as "similar product" signals.
GENERIC_CATEGORIES = {'all-products', 'best-sellers'}

SYNONYMS = {
    'digestion': ['digest', 'digestive', 'ajwain', 'jeera', 'saunf', 'churan'],
    'digestive': ['digest', 'digestion'],
    'diabetic': ['sugar-free', 'sugar free', 'zero sugar', 'diabetic'],
    'sugarfree': ['sugar-free', 'sugar free', 'zero sugar'],
    'kids': ['tiny-miny', 'tiny miny', 'chocolate', 'colorful', 'rainbow', 'sugar balls'],
    'children': ['tiny-miny', 'chocolate', 'colorful'],
    'gift': ['gift', 'hamper', 'combo'],
    'gifting': ['gift', 'hamper', 'combo'],
    'wedding': ['gift', 'hamper', 'combo', 'wedding'],
    'diwali': ['diwali', 'gift', 'hamper', 'combo'],
    'fennel': ['saunf', 'fennel'],
    'cardamom': ['elaichi', 'cardamom'],
    'betel': ['pan', 'paan', 'supari', 'betel'],
    'paan': ['pan', 'paan'],
    'fresh': ['mint', 'fresh', 'refresh'],
    'breath': ['mint', 'breath', 'fresh'],
    'tangy': ['imli', 'amchur', 'tangy', 'churan'],
    'spicy': ['spicy', 'adrak', 'jeera', 'masala'],
    'sweet': ['meetha', 'sweet', 'honey', 'caramel', 'chocolate'],
}

STOPWORDS = {'the', 'and', 'for', 'with', 'any', 'some', 'want', 'need', 'something', 'show', 'have', 'you',
             'your', 'please', 'products', 'product', 'item', 'items', 'what', 'which', 'good', 'best'}


def parse_weight_grams(weight: str) -> float | None:
    m = re.match(r'\s*([\d.]+)\s*(kg|g|gm|gms|gram|grams)?', (weight or '').lower())
    if not m:
        return None
    value = float(m.group(1))
    return value * 1000 if m.group(2) == 'kg' else value


def _money(value) -> float:
    return float(Decimal(value).quantize(Decimal('0.01')))


def product_queryset():
    return Product.objects.prefetch_related('categories', 'images', 'variants')


def variant_info(v: ProductVariant) -> dict:
    grams = parse_weight_grams(v.weight)
    info = {
        'weight': v.weight,
        'price': _money(v.discounted_price),
        'original_price': _money(v.original_price),
        'in_stock': v.in_stock,
    }
    if v.original_price and v.original_price > v.discounted_price:
        info['discount_percent'] = round(100 * (1 - float(v.discounted_price) / float(v.original_price)))
    if grams:
        info['price_per_100g'] = round(float(v.discounted_price) / grams * 100, 2)
    return info


def product_card(p: Product) -> dict:
    variants = list(p.variants.all())
    in_stock = [v for v in variants if v.in_stock]
    cheapest = min(in_stock or variants, key=lambda v: v.discounted_price, default=None)
    images = list(p.images.all())
    return {
        'id': p.id,
        'name': p.name,
        'short': p.short,
        'url': f'/products/{p.short}',
        'image': images[0].image_path if images else '',
        'price_from': _money(cheapest.discounted_price) if cheapest else None,
        'original_from': _money(cheapest.original_price) if cheapest else None,
        'default_variant': cheapest.weight if cheapest else None,
        'in_stock': bool(in_stock),
        'variants': [{'weight': v.weight, 'price': _money(v.discounted_price), 'in_stock': v.in_stock}
                     for v in variants],
    }


def product_summary(p: Product) -> dict:
    """Compact listing for the model (cards carry the visuals)."""
    variants = list(p.variants.all())
    about = (p.about or '').strip()
    return {
        'name': p.name,
        'slug': p.short,
        'url': f'/products/{p.short}',
        'categories': [c.name for c in p.categories.all() if c.route not in GENERIC_CATEGORIES],
        'benefits': (p.benefits or [])[:4],
        'about': about[:220] + ('…' if len(about) > 220 else ''),
        'variants': [variant_info(v) for v in variants],
        'in_stock': any(v.in_stock for v in variants),
    }


def product_detail(p: Product) -> dict:
    data = product_summary(p)
    data.update({
        'about': p.about or '',
        'more_info': p.footer or '',
        'benefits': p.benefits or [],
        'ingredients': p.ingredients or [],
        'nutritional_value': p.nutritional_value or {},
    })
    return data


def resolve_product(identifier: str) -> Product | None:
    """Find a product by slug, exact name, or best fuzzy name match."""
    ident = (identifier or '').strip().lower().rstrip('/')
    if not ident:
        return None
    ident = ident.split('/products/')[-1]
    qs = product_queryset()
    p = qs.filter(short__iexact=ident).first() or qs.filter(name__iexact=ident).first()
    if p:
        return p
    tokens = [t for t in re.split(r'[\s\-_]+', ident) if len(t) > 2]
    best, best_score = None, 0
    for cand in qs:
        hay = f'{cand.name} {cand.short}'.lower()
        score = sum(1 for t in tokens if t in hay)
        if score > best_score:
            best, best_score = cand, score
    return best if best_score >= max(1, len(tokens) // 2) else None


def _expand_terms(query: str) -> list[str]:
    words = [w for w in re.split(r'[^a-z0-9\-]+', (query or '').lower()) if len(w) > 2 and w not in STOPWORDS]
    terms = list(words)
    for w in words:
        terms.extend(SYNONYMS.get(w.replace('-', ''), []))
    if 'sugar' in words and ('free' in words or 'less' in words):
        terms.extend(SYNONYMS['sugarfree'])
    return list(dict.fromkeys(terms))


def _score(p: Product, terms: list[str]) -> int:
    if not terms:
        return 0
    name = p.name.lower()
    cats = ' '.join(f'{c.name} {c.route}' for c in p.categories.all()).lower()
    benefits = ' '.join(p.benefits or []).lower()
    ingredients = ' '.join(p.ingredients or []).lower()
    about = f'{p.about or ""} {p.footer or ""}'.lower()
    score = 0
    for t in terms:
        score += 6 * (t in name) + 4 * (t in cats) + 3 * (t in benefits) + 2 * (t in ingredients) + (t in about)
    return score


def _matches_category(p: Product, category: str) -> bool:
    c = category.strip().lower()
    return any(c in (cat.route.lower(), cat.name.lower()) or c in cat.route.lower() for cat in p.categories.all())


def best_seller_products(limit: int = 6) -> list[Product]:
    sold = (OrderItem.objects.exclude(product=None).values('product')
            .annotate(units=Sum('quantity')).order_by('-units')[:limit])
    ids = [row['product'] for row in sold]
    featured = list(product_queryset().filter(categories__route='best-sellers'))
    by_id = {p.id: p for p in product_queryset().filter(id__in=ids)}
    ordered = [by_id[i] for i in ids if i in by_id]
    for p in featured:
        if p not in ordered:
            ordered.append(p)
    return ordered[:limit]


def build_catalog_tools(ctx: ChatContext) -> list:

    @tool(parse_docstring=True)
    def search_products(query: str = '', category: str = '', max_price: float | None = None,
                        sugar_free_only: bool = False, in_stock_only: bool = True, limit: int = 6) -> str:
        """Search the Crumbs catalog by need, taste, ingredient, occasion or name.

        Use for recommendations ("something for digestion", "sugar-free for my dad", "kids", "under 200").
        Matching product cards are shown to the customer automatically under your reply.

        Args:
            query: Free-text need/taste/ingredient/occasion, e.g. "digestion after meals", "rose", "spicy".
            category: Optional category route or name, e.g. "sugar-free", "mukhwas", "churan", "supari", "pan", "tiny-miny", "gifts-combos".
            max_price: Optional maximum price in INR for at least one available pack size.
            sugar_free_only: Only return sugar-free / diabetic-friendly products.
            in_stock_only: Only return products with at least one pack in stock.
            limit: Maximum number of products to return (1-8).
        """
        limit = max(1, min(int(limit or 6), 8))
        products = list(product_queryset())
        if category:
            products = [p for p in products if _matches_category(p, category)]
        if sugar_free_only:
            products = [p for p in products
                        if _matches_category(p, 'sugar-free') or 'sugar' in p.name.lower()
                        or 'diabetic' in p.name.lower()]
        if in_stock_only:
            products = [p for p in products if any(v.in_stock for v in p.variants.all())]
        if max_price:
            products = [p for p in products
                        if any(v.in_stock and float(v.discounted_price) <= max_price for v in p.variants.all())]

        terms = _expand_terms(query)
        if terms:
            scored = sorted(((p, _score(p, terms)) for p in products), key=lambda x: -x[1])
            results = [p for p, s in scored if s > 0][:limit]
        else:
            top = {p.id for p in best_seller_products(limit=20)}
            results = sorted(products, key=lambda p: (p.id not in top, p.name))[:limit]

        for p in results:
            ctx.add_card(product_card(p))
        return to_json({
            'count': len(results),
            'products': [product_summary(p) for p in results],
            'note': None if results else 'No match. Try broader words, list_categories, or remove filters.',
        })

    @tool(parse_docstring=True)
    def get_product_details(product: str) -> str:
        """Get full details of one product: description, benefits, ingredients, nutrition, all pack sizes with price, discount, price per 100g and stock.

        Args:
            product: Product slug (e.g. "digestive-mukhwas"), product URL, or product name.
        """
        p = resolve_product(product)
        if not p:
            return to_json({'error': f'No product found for "{product}". Use search_products to find it.'})
        ctx.add_card(product_card(p))
        return to_json(product_detail(p))

    @tool(parse_docstring=True)
    def compare_products(products: list[str]) -> str:
        """Compare 2-4 products side by side (benefits, ingredients, pack sizes, prices, value per 100g).

        Args:
            products: Product slugs or names to compare.
        """
        found, missing = [], []
        for ident in products[:4]:
            p = resolve_product(ident)
            if p:
                found.append(p)
                ctx.add_card(product_card(p))
            else:
                missing.append(ident)
        return to_json({'products': [product_detail(p) for p in found], 'not_found': missing})

    @tool
    def list_categories() -> str:
        """List all product categories with their product counts and page links."""
        rows = []
        for c in Category.objects.all():
            rows.append({'name': c.name, 'route': c.route, 'description': c.text,
                         'product_count': c.products.count(), 'url': f'/collections/{c.route}'})
        return to_json(rows)

    @tool(parse_docstring=True)
    def get_best_sellers(limit: int = 6) -> str:
        """Most-loved / best-selling products (by units sold plus the store's featured picks).

        Args:
            limit: Number of products (1-8).
        """
        results = best_seller_products(limit=max(1, min(int(limit or 6), 8)))
        for p in results:
            ctx.add_card(product_card(p))
        return to_json([product_summary(p) for p in results])

    @tool(parse_docstring=True)
    def get_frequently_bought_together(product: str, limit: int = 4) -> str:
        """Products customers often buy together with a given product (for cross-sell suggestions).

        Args:
            product: Product slug or name.
            limit: Number of suggestions (1-6).
        """
        p = resolve_product(product)
        if not p:
            return to_json({'error': f'No product found for "{product}".'})
        limit = max(1, min(int(limit or 4), 6))
        order_ids = OrderItem.objects.filter(product=p).values_list('order_id', flat=True)
        counts = Counter(OrderItem.objects.filter(order_id__in=list(order_ids))
                         .exclude(product=p).exclude(product=None)
                         .values_list('product_id', flat=True))
        ids = [pid for pid, _ in counts.most_common(limit)]
        basis = 'bought together by other customers'
        suggestions = list(product_queryset().filter(id__in=ids))
        if len(suggestions) < limit:
            cats = [c.id for c in p.categories.all() if c.route not in GENERIC_CATEGORIES]
            extra = product_queryset().filter(categories__in=cats).exclude(id=p.id).exclude(
                id__in=[s.id for s in suggestions]).distinct()[:limit - len(suggestions)]
            suggestions += list(extra)
            if not ids:
                basis = 'similar products from the same category'
        suggestions = [s for s in suggestions if any(v.in_stock for v in s.variants.all())]
        for s in suggestions:
            ctx.add_card(product_card(s))
        return to_json({'for_product': p.name, 'basis': basis,
                        'suggestions': [product_summary(s) for s in suggestions]})

    @tool(parse_docstring=True)
    def plan_gift_order(budget_per_pack: float, number_of_packs: int = 1, preferences: str = '') -> str:
        """Suggest gift packs that fit a per-pack budget and compute the total (Diwali, weddings, corporate, return gifts).

        Args:
            budget_per_pack: Maximum price per pack/gift in INR.
            number_of_packs: How many packs/gifts are needed.
            preferences: Optional taste/occasion notes, e.g. "sugar-free", "premium", "kids".
        """
        packs = max(1, int(number_of_packs or 1))
        terms = _expand_terms(preferences)
        options = []
        for p in product_queryset():
            for v in p.variants.all():
                if v.in_stock and float(v.discounted_price) <= budget_per_pack:
                    is_gift = _matches_category(p, 'gifts-combos')
                    options.append((p, v, is_gift, _score(p, terms)))
        # Gift/combos first, then preference match, then closest to budget (best use of budget).
        options.sort(key=lambda o: (not o[2], -o[3], budget_per_pack - float(o[1].discounted_price)))
        picked, seen = [], set()
        for p, v, is_gift, _ in options:
            if p.id in seen:
                continue
            seen.add(p.id)
            picked.append({
                'product': p.name, 'slug': p.short, 'url': f'/products/{p.short}', 'weight': v.weight,
                'price_per_pack': _money(v.discounted_price),
                'total_for_all_packs': _money(v.discounted_price * packs),
                'is_gift_or_combo': is_gift,
            })
            ctx.add_card(product_card(p))
            if len(picked) >= 6:
                break
        return to_json({
            'number_of_packs': packs,
            'budget_per_pack': budget_per_pack,
            'options': picked,
            'bulk_hint': ('Large quantity — offer a bulk/corporate enquiry (special pricing & custom '
                          'packaging/branding) via create_bulk_order_enquiry.') if packs >= 25 else None,
        })

    @tool(parse_docstring=True)
    def add_to_cart(product: str, weight: str = '', quantity: int = 1) -> str:
        """Add a product pack to the customer's cart. Only call when the customer clearly asked to add it.

        Args:
            product: Product slug or name.
            weight: Pack size exactly as listed, e.g. "100gm". Leave empty only if the product has a single pack size.
            quantity: Number of packs (1-20).
        """
        p = resolve_product(product)
        if not p:
            return to_json({'error': f'No product found for "{product}".'})
        variants = list(p.variants.all())
        quantity = max(1, min(int(quantity or 1), 20))
        variant = None
        if weight:
            wanted = parse_weight_grams(weight)
            variant = next((v for v in variants if v.weight.lower() == weight.strip().lower()), None) or \
                next((v for v in variants if wanted and parse_weight_grams(v.weight) == wanted), None)
        elif len(variants) == 1:
            variant = variants[0]
        if not variant:
            return to_json({'error': 'Please ask the customer which pack size they want.',
                            'available_pack_sizes': [variant_info(v) for v in variants]})
        if not variant.in_stock:
            alternatives = [variant_info(v) for v in variants if v.in_stock]
            return to_json({'error': f'{p.name} {variant.weight} is out of stock.',
                            'in_stock_pack_sizes': alternatives})
        ctx.add_action({'type': 'add_to_cart', 'productId': p.id, 'variant': variant.weight,
                        'quantity': quantity, 'productName': p.name})
        return to_json({'status': 'added', 'product': p.name, 'weight': variant.weight, 'quantity': quantity,
                        'line_total': _money(variant.discounted_price * quantity),
                        'checkout_url': '/checkout'})

    @tool(parse_docstring=True)
    def add_to_wishlist(product: str) -> str:
        """Save a product to the customer's wishlist.

        Args:
            product: Product slug or name.
        """
        p = resolve_product(product)
        if not p:
            return to_json({'error': f'No product found for "{product}".'})
        ctx.add_action({'type': 'add_to_wishlist', 'productId': p.id, 'productName': p.name})
        return to_json({'status': 'saved', 'product': p.name, 'wishlist_url': '/wishlist'})

    @tool
    def view_cart() -> str:
        """Show what is in the customer's cart with current prices, stock and money-saving tips (e.g. a larger pack is cheaper per 100g)."""
        items = ctx.cart_snapshot
        if not items and ctx.is_authenticated:
            from accounts.models import CartItem
            items = [{'productId': c.product_id, 'variant': c.variant, 'quantity': c.quantity}
                     for c in CartItem.objects.filter(user=ctx.user)]
        lines, total, tips = [], Decimal('0'), []
        for item in items[:30]:
            try:
                p = product_queryset().get(id=int(item.get('productId')))
            except (Product.DoesNotExist, TypeError, ValueError):
                continue
            variants = list(p.variants.all())
            v = next((x for x in variants if x.weight == item.get('variant')), None)
            if not v:
                continue
            qty = max(1, int(item.get('quantity') or 1))
            subtotal = v.discounted_price * qty
            total += subtotal
            lines.append({'product': p.name, 'weight': v.weight, 'quantity': qty,
                          'unit_price': _money(v.discounted_price), 'subtotal': _money(subtotal),
                          'in_stock': v.in_stock})
            grams = parse_weight_grams(v.weight)
            if grams:
                per100 = float(v.discounted_price) / grams * 100
                for other in variants:
                    og = parse_weight_grams(other.weight)
                    if other.in_stock and og and og > grams and og <= grams * qty * 1.5:
                        other100 = float(other.discounted_price) / og * 100
                        if other100 < per100 * 0.95:
                            tips.append(f'{p.name}: the {other.weight} pack costs ₹{other100:.0f}/100g vs '
                                        f'₹{per100:.0f}/100g for {v.weight}.')
                            break
        if not lines:
            return to_json({'cart': [], 'note': 'The cart is empty.'})
        return to_json({'cart': lines, 'total': _money(total), 'savings_tips': tips,
                        'out_of_stock_warning': any(not l['in_stock'] for l in lines),
                        'checkout_url': '/checkout'})

    return [search_products, get_product_details, compare_products, list_categories, get_best_sellers,
            get_frequently_bought_together, plan_gift_order, add_to_cart, add_to_wishlist, view_cart]
