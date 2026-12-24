import { Component, OnInit } from '@angular/core';
import { Header } from '../header/header';
import { Footer } from '../footer/footer';
import { WhyChooseUs } from '../why-choose-us/why-choose-us';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Cartservice } from '../../services/cartservice';
import { CardString, PAINTED_CARDS } from '../shared/card-string/card-string';
import { CatalogService } from '../../services/catalog.service';
import { Wishlistservice } from '../../services/wishlistservice';
import { KbService } from '../../services/kb.service';
import { Category, Product, ProductList, ProductVariant } from '../../models/catalog.models';

type ProductTab = 'description' | 'shipping' | 'reviews';

@Component({
  selector: 'app-product-page',
  standalone: true,
  imports: [Header, Footer, WhyChooseUs, CommonModule, FormsModule, RouterLink, CardString],
  templateUrl: './product-page.html',
  styleUrl: './product-page.css'
})
export class ProductPage implements OnInit {

  productsId: string | null = null;
  selectedProduct: Product | null = null;
  selectedWeight: ProductVariant | null = null;
  quantity = 1;
  imageList: string[] = [];
  selectedImage = '';
  currentIndex = 0;
  failed = false;
  related: ProductList[] = [];
  private storeEmail = '';
  readonly painted = PAINTED_CARDS;
  activeTab: ProductTab = 'description';
  showAskQuestion = false;
  shareCopied = false;

  askForm = {
    name: '',
    email: '',
    message: ''
  };

  constructor(
    private route: ActivatedRoute,
    private cartService: Cartservice,
    private catalogService: CatalogService,
    public wishlistService: Wishlistservice,
    private kb: KbService
  ) { }

  ngOnInit(): void {
    this.route.paramMap.subscribe(params => {
      this.productsId = params.get('short');

      this.selectedProduct = null;
      this.failed = false;
      this.related = [];

      if (this.productsId) {
        this.catalogService.getProduct(this.productsId).subscribe({
          next: (product) => {
            this.selectedProduct = product;
            this.imageList = product.images.filter(img => img !== undefined).map(img => img.image_path);
            this.selectedImage = this.imageList[0] ?? '';
            // Default to first in-stock variant, fallback to first variant
            this.selectedWeight = product.variants.find(v => v.in_stock) ?? product.variants[0] ?? null;
            this.currentIndex = 0;
            this.quantity = 1;
            this.activeTab = 'description';
            this.loadRelated(product);
          },
          error: (err) => { console.error('Error loading product:', err); this.failed = true; }
        });
      }
    });

    this.kb.getStoreInfo().subscribe({ next: info => this.storeEmail = info['email'] ?? '', error: () => undefined });
  }

  /** The most specific category: "Best Sellers" and "All Products" say little about what the product is. */
  get mainCategory(): Category | null {
    const cats = this.selectedProduct?.categories ?? [];
    return cats.find(c => !['all-products', 'best-sellers'].includes(c.route)) ?? cats[0] ?? null;
  }

  private loadRelated(product: Product): void {
    const category = this.mainCategory?.route;
    if (!category) return;
    this.catalogService.getProducts({ category }).subscribe({
      next: products => {
        if (this.selectedProduct !== product) return; // the visitor has already moved on
        this.related = products.filter(p => p.id !== product.id && p.variants.some(v => v.in_stock)).slice(0, 4);
      },
      error: () => undefined
    });
  }

  fromPrice(product: ProductList): string {
    return (product.variants.find(v => v.in_stock) ?? product.variants[0]).discounted_price;
  }

  get total(): number {
    return this.selectedWeight ? parseFloat(this.selectedWeight.discounted_price) * this.quantity : 0;
  }

  get hasDiscount(): boolean {
    if (!this.selectedWeight) return false;
    const original = parseFloat(this.selectedWeight.original_price);
    const discounted = parseFloat(this.selectedWeight.discounted_price);
    return original > discounted;
  }

  get savePercent(): number {
    if (!this.selectedWeight || !this.hasDiscount) return 0;
    const original = parseFloat(this.selectedWeight.original_price);
    const discounted = parseFloat(this.selectedWeight.discounted_price);
    return Math.round(((original - discounted) / original) * 100);
  }

  get isInWishlist(): boolean {
    return this.selectedProduct
      ? this.wishlistService.isInWishlist(this.selectedProduct.id)
      : false;
  }

  get nutritionalEntries(): { key: string; value: string }[] {
    if (!this.selectedProduct?.nutritional_value) return [];
    return Object.entries(this.selectedProduct.nutritional_value).map(([key, value]) => ({
      key,
      value
    }));
  }

  increaseQty(): void {
    this.quantity++;
  }

  decreaseQty(): void {
    if (this.quantity > 1) {
      this.quantity--;
    }
  }

  selectWeight(variant: ProductVariant): void {
    this.selectedWeight = variant;
  }

  addToCart(): void {
    if (!this.selectedWeight || !this.selectedProduct) return;
    if (!this.selectedWeight.in_stock) return; // guard — should never reach here via UI
    this.cartService.addToCart(
      this.selectedProduct.id,
      this.selectedWeight.weight,
      this.quantity
    );
  }

  toggleWishlist(): void {
    if (!this.selectedProduct) return;
    this.wishlistService.toggleWishlist(this.selectedProduct.id);
  }

  selectImage(index: number): void {
    this.currentIndex = index;
    this.selectedImage = this.imageList[this.currentIndex];
  }

  nextImage(): void {
    if (!this.imageList.length) return;
    this.currentIndex = (this.currentIndex + 1) % this.imageList.length;
    this.selectedImage = this.imageList[this.currentIndex];
  }

  prevImage(): void {
    if (!this.imageList.length) return;
    this.currentIndex = (this.currentIndex - 1 + this.imageList.length) % this.imageList.length;
    this.selectedImage = this.imageList[this.currentIndex];
  }

  setActiveTab(tab: ProductTab): void {
    this.activeTab = tab;
  }

  toggleAskQuestion(): void {
    this.showAskQuestion = !this.showAskQuestion;
  }

  submitQuestion(): void {
    if (!this.askForm.name || !this.askForm.email || !this.askForm.message) {
      alert('Please fill in all required fields.');
      return;
    }
    // There is no question inbox on the server, so hand the question to the visitor's own email app.
    const subject = `Question about ${this.selectedProduct?.name}`;
    const body = `${this.askForm.message}\n\n${this.askForm.name}\n${this.askForm.email}`;
    window.location.href = `mailto:${this.storeEmail}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    this.askForm = { name: '', email: '', message: '' };
    this.showAskQuestion = false;
  }

  shareProduct(): void {
    const url = window.location.href;
    navigator.clipboard.writeText(url).then(() => {
      this.shareCopied = true;
      setTimeout(() => (this.shareCopied = false), 2000);
    });
  }

}
