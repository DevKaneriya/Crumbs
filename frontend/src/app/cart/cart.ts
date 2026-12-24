import { Component, effect, OnInit } from '@angular/core';
import { Cartservice, CartItem } from '../../services/cartservice';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { CardString } from '../shared/card-string/card-string';
import { CatalogService } from '../../services/catalog.service';
import { ProductList } from '../../models/catalog.models';

@Component({
  selector: 'app-cart',
  standalone: true,
  imports: [CommonModule, CardString],
  templateUrl: './cart.html',
  styleUrl: './cart.css'
})
export class Cart implements OnInit {

  products: ProductList[] = [];
  cartItems: any[] = [];
  totalAmount: number = 0;

  constructor(
    public cartService: Cartservice,
    private router: Router,
    private catalogService: CatalogService
  ) {
    effect(() => {
      this.loadCart();
    });
  }

  ngOnInit() {
    // Load products from API
    this.catalogService.getProducts().subscribe({
      next: (products) => {
        this.products = products;
        this.loadCart();
      },
      error: (err) => console.error('Error loading products:', err)
    });
  }

  loadCart() {
    const cart: CartItem[] = this.cartService.cart();
    
    if (this.products.length === 0) return;

    this.cartItems = cart.map(item => {
      const product = this.products.find((p: ProductList) => p.id === item.productId);
      
      if (!product) return null;

      const variant = product.variants.find(v => v.weight === item.variant);
      
      if (!variant) return null;

      const discountedPrice = parseFloat(variant.discounted_price);
      const originalPrice = parseFloat(variant.original_price);

      return {
        productId: item.productId,
        variant: item.variant,
        quantity: item.quantity,
        name: product.name,
        route: product.short,
        image: product.images[0]?.image_path,
        price: discountedPrice,
        original: originalPrice,
        actualsubtotal: originalPrice * item.quantity,
        subtotal: discountedPrice * item.quantity
      };
    }).filter(item => item !== null);

    this.calculateTotal();
  }

  readonly freeShippingAt = 599;

  get savings(): number {
    return this.cartItems.reduce((sum, i) => sum + (i.actualsubtotal - i.subtotal), 0);
  }
  get remainingForFreeShipping(): number {
    return Math.max(0, this.freeShippingAt - this.totalAmount);
  }
  get shipProgress(): number {
    return Math.min(100, (this.totalAmount / this.freeShippingAt) * 100);
  }

  calculateTotal() {
    this.totalAmount = this.cartItems.reduce((sum, item) => sum + item.subtotal, 0);
  }

  increaseQty(item: any) {
    item.quantity++;
    this.cartService.addToCart(item.productId, item.variant, 1);
    item.subtotal = item.quantity * item.price;
    this.calculateTotal();
  }

  decreaseQty(item: any) {
    if (item.quantity > 1) {
      item.quantity--;
      this.cartService.addToCart(item.productId, item.variant, -1);
      item.subtotal = item.quantity * item.price;
      this.calculateTotal();
    }
  }

  removeItem(item: any) {
    this.cartService.removeFromCart(item.productId, item.variant);
    this.loadCart();
  }

  clearCart() {
    this.cartService.clearCart();
    this.loadCart();
  }


  navigate(path: string, slug?: string) {
    if (slug) {
      this.router.navigate([path, slug]);
    } else {
      this.router.navigate([path]);
    }
    this.cartService.closeCart();
  }

}
