import { Component, HostListener, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { Subscription } from 'rxjs';
import {
  OrderService,
  AdminOrder,
  OrderStats,
  AdminOrderFilters,
  StockVariant,
  CustomerInsight,
  OrderLog,
  AdminLogsFilters,
} from '../../services/order.service';
import { Auth } from '../../services/auth';

/** One bar of the sales chart: a day, or a week when the range is 90 days. */
interface SalesBar { name: string; date: string; title: string; count: number; revenue: number; height: number; label: boolean; }

export type AdminTab = 'dashboard' | 'orders' | 'stock' | 'customers' | 'logs';

@Component({
  selector: 'app-admin-orders',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './admin-orders.html',
  styleUrl: './admin-orders.css',
})
export class AdminOrders implements OnInit {

  activeTab: AdminTab = 'dashboard';

  // ── Dashboard / Stats ─────────────────────────────────────────────────────
  stats: OrderStats | null = null;
  statsLoading = true;
  statsError = '';
  readonly PERIODS = [7, 30, 90];
  periodDays = 7;
  bars: SalesBar[] = [];
  recentOrders: AdminOrder[] = [];
  private statsSub?: Subscription;

  // ── Orders tab ────────────────────────────────────────────────────────────
  orders: AdminOrder[] = [];
  ordersLoading = true;
  selectedOrder: AdminOrder | null = null;
  updateLoading = false;
  updateSuccess = false;
  addressCopied = false;
  ordersErrorMsg = '';
  detailError = '';
  newStatus = '';
  updateNote = '';

  filters: AdminOrderFilters = {};
  searchInput = '';
  selectedStatusFilter = '';
  selectedPaymentFilter = '';
  dateFrom = '';
  dateTo = '';

  // ── Stock tab ─────────────────────────────────────────────────────────────
  stockItems: StockVariant[] = [];
  stockLoading = false;
  stockSearchInput = '';
  stockFilter: '' | 'true' | 'false' = '';
  stockToggling = new Set<number>();
  stockError = '';

  // ── Customers tab ─────────────────────────────────────────────────────────
  customers: CustomerInsight[] = [];
  customersLoading = false;
  customerSearch = '';
  customerOrdering = '-total_spent';
  customersError = '';
  expandedCustomerId: number | null = null;
  customerOrders: AdminOrder[] = [];
  customerOrdersLoading = false;

  // ── Logs tab ───────────────────────────────────────────────────────────────
  logs: OrderLog[] = [];
  logsLoading = false;
  logsError = '';
  logSearchInput = '';
  logStatusFromFilter = '';
  logStatusToFilter = '';
  logDateFrom = '';
  logDateTo = '';
  logFilters: AdminLogsFilters = {};

  readonly STATUS_OPTIONS = ['Pending', 'Paid', 'Shipped', 'Delivered', 'Cancelled'];
  readonly QUEUES = [{ value: 'to_ship', name: 'To ship' }, { value: 'unpaid_online', name: 'Payment not finished' }];
  readonly PAYMENT_OPTIONS = ['COD', 'Card', 'UPI', 'NetBanking', 'Wallet'];

  private searchTimer?: ReturnType<typeof setTimeout>;
  private ordersSub?: Subscription;
  private customersSub?: Subscription;
  private customerOrdersSub?: Subscription;
  private logsSub?: Subscription;

  constructor(
    private orderService: OrderService,
    public auth: Auth,
  ) {}

  ngOnInit(): void {
    this.loadStats();
    this.loadOrders();
    this.loadStock(); // the menu badge and the switches in an open order need it
  }

  // ── Tab navigation ────────────────────────────────────────────────────────

  setTab(tab: AdminTab): void {
    this.activeTab = tab;
    this.selectedOrder = null;
    if (tab === 'stock' && this.stockItems.length === 0 && !this.stockLoading) this.loadStock();
    if (tab === 'customers' && this.customers.length === 0) this.loadCustomers();
    if (tab === 'logs' && this.logs.length === 0) this.loadLogs();
  }

  /** From the dashboard: the orders list, already filtered. */
  showOrders(status: string): void {
    this.selectedStatusFilter = status;
    this.setTab('orders');
    this.applyFilters();
  }

  /** From the dashboard: the orders list with this order open. */
  showOrder(order: AdminOrder): void {
    this.setTab('orders');
    this.openDetail(order);
  }

  /** Search while typing, once the typing pauses. */
  searchSoon(run: () => void): void {
    clearTimeout(this.searchTimer);
    this.searchTimer = setTimeout(run, 350);
  }

  @HostListener('document:keydown.escape')
  onEscape(): void {
    if (this.selectedOrder) this.closeDetail();
  }

  // ── Stats ─────────────────────────────────────────────────────────────────

  loadStats(): void {
    this.statsLoading = true;
    this.statsSub?.unsubscribe();
    this.statsSub = this.orderService.adminGetStats(this.periodDays).subscribe({
      next: (data) => {
        this.stats = data;
        this.statsError = '';
        this.bars = data.period ? this.toBars(data.period.daily) : [];
        this.statsLoading = false;
      },
      error: () => { this.statsError = 'Could not load the numbers.'; this.statsLoading = false; },
    });
  }

  setPeriod(days: number): void {
    this.periodDays = days;
    this.loadStats();
  }

  private toBars(daily: { day: string; count: number; revenue: number }[]): SalesBar[] {
    const size = daily.length > 31 ? 7 : 1;
    const date = (day: string) => new Date(day + 'T00:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
    const groups: (typeof daily)[] = [];
    for (let end = daily.length; end > 0; end -= size) groups.unshift(daily.slice(Math.max(0, end - size), end));
    const totals = groups.map(g => g.reduce((s, d) => s + d.revenue, 0));
    const top = Math.max(...totals);
    const best = totals.indexOf(top);
    const last = groups.length - 1;
    const step = groups.length > 7 ? (size > 1 ? 3 : 7) : 1; // name every bar only when there is room
    return groups.map((g, i) => {
      const first = date(g[0].day), end = date(g[g.length - 1].day);
      const named = (last - i) % step === 0;
      return {
        name: named && last < 7 ? new Date(g[0].day + 'T00:00').toLocaleDateString('en-IN', { weekday: 'short' }) : '',
        date: named ? first : '',
        title: first === end ? first : `${first} to ${end}`,
        count: g.reduce((s, d) => s + d.count, 0),
        revenue: totals[i],
        height: top ? (totals[i] / top) * 100 : 0,
        label: top > 0 && (i === best || (last < 7 && i === last && totals[i] > 0)),
      };
    });
  }

  /** "12% vs previous 30 days", with the direction for its arrow and colour. */
  change(now: number, before: number): { text: string; dir: 'up' | 'down' | 'same' } {
    const base = `previous ${this.stats?.period.days} days`;
    if (!before) return { text: now ? `None in ${base}` : `Same as ${base}`, dir: 'same' };
    const pct = Math.round(((now - before) / before) * 100);
    if (!pct) return { text: `Same as ${base}`, dir: 'same' };
    return { text: `${Math.abs(pct)}% vs ${base}`, dir: pct > 0 ? 'up' : 'down' };
  }

  share(part: number, whole: number): number { return whole ? (part / whole) * 100 : 0; }

  get repeatRate(): number {
    return this.stats ? Math.round(this.share(this.stats.repeat_buyers, this.stats.buyers)) : 0;
  }

  get statusSplit(): { status: string; count: number }[] {
    const s = this.stats;
    if (!s) return [];
    return [
      { status: 'Pending', count: s.pending }, { status: 'Paid', count: s.paid },
      { status: 'Shipped', count: s.shipped }, { status: 'Delivered', count: s.delivered },
      { status: 'Cancelled', count: s.cancelled },
    ];
  }

  // ── Orders ────────────────────────────────────────────────────────────────

  loadOrders(): void {
    this.ordersLoading = true;
    this.ordersErrorMsg = '';
    this.ordersSub?.unsubscribe();
    this.ordersSub = this.orderService.adminGetOrders(this.filters).subscribe({
      next: (data) => {
        this.orders = data;
        if (!Object.values(this.filters).some(Boolean)) this.recentOrders = data.slice(0, 5);
        this.ordersLoading = false;
      },
      error: () => { this.ordersErrorMsg = 'Could not load the orders.'; this.ordersLoading = false; },
    });
  }

  applyFilters(): void {
    this.filters = {
      ...(this.QUEUES.some(q => q.value === this.selectedStatusFilter)
        ? { queue: this.selectedStatusFilter } : { status: this.selectedStatusFilter || undefined }),
      payment: this.selectedPaymentFilter || undefined,
      search: this.searchInput.trim() || undefined,
      date_from: this.dateFrom || undefined,
      date_to: this.dateTo || undefined,
    };
    this.loadOrders();
  }

  clearFilters(): void {
    this.searchInput = '';
    this.selectedStatusFilter = '';
    this.selectedPaymentFilter = '';
    this.dateFrom = '';
    this.dateTo = '';
    this.filters = {};
    this.loadOrders();
  }

  openDetail(order: AdminOrder): void {
    // The list already holds the whole order: show it at once, then refresh it.
    this.selectedOrder = order;
    this.newStatus = order.status;
    this.updateNote = '';
    this.updateSuccess = this.addressCopied = false;
    this.detailError = '';
    this.orderService.adminGetOrderDetail(order.id).subscribe({
      next: (data) => {
        if (this.selectedOrder !== order) return; // another order was opened, or this one was saved
        if (this.newStatus === order.status) this.newStatus = data.status;
        this.selectedOrder = data;
      },
      error: () => {
        if (this.selectedOrder === order) this.detailError = 'Could not refresh this order. It may be out of date.';
      },
    });
  }

  closeDetail(): void {
    this.selectedOrder = null;
    this.updateSuccess = false;
    this.detailError = '';
  }

  submitUpdate(): void {
    if (!this.selectedOrder || !this.newStatus) return;
    this.updateLoading = true;
    this.updateSuccess = false;
    this.detailError = '';
    const id = this.selectedOrder.id;
    this.orderService.adminUpdateOrder(id, { status: this.newStatus, note: this.updateNote })
      .subscribe({
        next: (updated) => {
          this.updateLoading = false;
          if (this.selectedOrder?.id === id) {
            this.selectedOrder = updated;
            this.newStatus = updated.status;
            this.updateNote = '';
            this.updateSuccess = true;
          }
          if (this.logs.length) this.loadLogs();
          const idx = this.orders.findIndex((o) => o.id === updated.id);
          if (idx !== -1) this.orders[idx] = updated;
          this.recentOrders = this.recentOrders.map(o => o.id === id ? updated : o);
          // refresh stats counts
          this.loadStats();
          setTimeout(() => (this.updateSuccess = false), 3000);
        },
        error: () => { this.updateLoading = false; this.detailError = 'Could not save. Please try again.'; },
      });
  }

  totalItems(order: AdminOrder): number {
    return order.items.reduce((s, i) => s + i.quantity, 0);
  }

  /** What the owner needs to know about the money of an order. */
  paymentState(o: AdminOrder): { text: string; tone: string } {
    if (o.status === 'Cancelled') return { text: 'Order cancelled', tone: 'status-cancelled' };
    if (o.payment_method === 'COD') {
      return o.status === 'Delivered' || o.status === 'Paid'
        ? { text: 'Cash collected', tone: 'status-delivered' }
        : { text: `Collect ${this.inr(o.total_amount)} on delivery`, tone: 'status-pending' };
    }
    return o.status === 'Pending'
      ? { text: 'Payment not finished', tone: 'status-cancelled' }
      : { text: 'Paid online', tone: 'status-delivered' };
  }

  whatsapp(o: AdminOrder): string {
    const digits = o.phone.replace(/\D/g, '');
    const text = `Hello ${o.full_name}, this is Crumbs about your order #${o.id}.`;
    return `https://wa.me/${digits.length === 10 ? '91' + digits : digits}?text=${encodeURIComponent(text)}`;
  }

  private addressLines(o: AdminOrder): string[] {
    return [o.full_name, o.address_line, `${o.city}, ${o.state} ${o.pincode}`, `Phone: ${o.phone}`];
  }

  copyAddress(o: AdminOrder): void {
    navigator.clipboard.writeText(this.addressLines(o).join('\n')).then(
      () => { this.addressCopied = true; setTimeout(() => (this.addressCopied = false), 2500); },
      () => { this.detailError = 'Could not copy the address.'; },
    );
  }

  /** Prints from a hidden frame, so the dashboard itself stays as it is. */
  printSlip(o: AdminOrder): void {
    const safe = (v: unknown) => String(v).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
    const rows = o.items.map(i =>
      `<tr><td>${safe(i.product_name)}</td><td>${safe(i.variant_weight)}</td><td>${i.quantity}</td><td>${this.inr(i.subtotal)}</td></tr>`).join('');
    const frame = document.createElement('iframe');
    frame.className = 'print-frame';
    frame.style.cssText = 'position:fixed;width:0;height:0;border:0';
    frame.srcdoc = `<!doctype html><meta charset="utf-8"><title>Crumbs order ${o.id}</title><style>
      body{font:14px/1.5 Arial,sans-serif;color:#000;margin:24px}h1{font-size:24px;margin:0}h2{font-size:15px;margin:22px 0 4px}
      table{width:100%;border-collapse:collapse;margin-top:20px}th,td{padding:8px 0;text-align:left;border-bottom:1px solid #bbb}
      th:nth-child(n+3),td:nth-child(n+3){text-align:right}.total{font-size:18px;font-weight:700;text-align:right;margin-top:14px}</style>
      <h1>Crumbs</h1><div>Order #${o.id}, ${new Date(o.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' })}</div>
      <h2>Ship to</h2>${this.addressLines(o).map(safe).join('<br>')}
      <table><tr><th>Item</th><th>Size</th><th>Qty</th><th>Amount</th></tr>${rows}</table>
      <div class="total">Total ${this.inr(o.total_amount)}</div><div style="text-align:right">${safe(this.paymentState(o).text)}</div>`;
    frame.onload = () => {
      const w = frame.contentWindow;
      if (!w) return;
      w.onafterprint = () => frame.remove();
      w.focus();
      w.print();
    };
    document.body.appendChild(frame);
  }

  exportOrdersCSV(): void {
    this.downloadCSV('orders',
      ['Order ID', 'Date', 'Customer', 'Email', 'Phone', 'Address', 'City', 'State', 'PIN', 'Items', 'Payment', 'Payment state', 'Status', 'Total'],
      this.orders.map(o => [
        o.id, new Date(o.created_at).toLocaleString('en-IN'), o.full_name, o.customer_email, o.phone, o.address_line, o.city, o.state, o.pincode,
        o.items.map(i => `${i.product_name} ${i.variant_weight} x ${i.quantity}`).join('; '),
        o.payment_method, this.paymentState(o).text, o.status, o.total_amount,
      ]));
  }

  // ── Stock ─────────────────────────────────────────────────────────────────

  /** Always the full list, so the counts stay right; search and filter happen here. */
  loadStock(): void {
    this.stockLoading = true;
    this.stockError = '';
    this.orderService.adminGetStock().subscribe({
      next: (data) => { this.stockItems = data; this.stockLoading = false; },
      error: () => { this.stockError = 'Could not load the stock list.'; this.stockLoading = false; },
    });
  }

  get visibleStock(): StockVariant[] {
    const q = this.stockSearchInput.trim().toLowerCase();
    return this.stockItems.filter(v =>
      (!q || v.product_name.toLowerCase().includes(q)) &&
      (!this.stockFilter || String(v.in_stock) === this.stockFilter));
  }

  /** Percent off the printed price, 0 when there is none. */
  discount(v: StockVariant): number {
    const full = Number(v.original_price), now = Number(v.discounted_price);
    return full > now ? Math.round(((full - now) / full) * 100) : 0;
  }

  toggleStock(variant: StockVariant): void {
    if (this.stockToggling.has(variant.id)) return;
    this.stockToggling.add(variant.id);
    this.stockError = this.detailError = '';
    this.orderService.adminToggleStock(variant.id, !variant.in_stock).subscribe({
      next: (updated) => {
        this.stockItems = this.stockItems.map(v => v.id === updated.id ? updated : v);
        this.stockToggling.delete(variant.id);
      },
      error: () => {
        this.stockToggling.delete(variant.id);
        this.stockError = this.detailError =
          `Could not change ${variant.product_name} (${variant.weight}). Please try again.`;
      },
    });
  }

  /** The stock entry behind an order line, if that product and size still exist. */
  variantOf(productName: string, weight: string): StockVariant | undefined {
    return this.stockItems.find(v => v.product_name === productName && v.weight === weight);
  }

  get outOfStockCount(): number {
    return this.stockItems.filter((v) => !v.in_stock).length;
  }

  get inStockCount(): number {
    return this.stockItems.length - this.outOfStockCount;
  }

  // ── Customers ─────────────────────────────────────────────────────────────

  loadCustomers(): void {
    this.customersLoading = true;
    this.customersError = '';
    this.customersSub?.unsubscribe();
    this.customersSub = this.orderService.adminGetCustomers(
      this.customerSearch.trim() || undefined,
      this.customerOrdering
    ).subscribe({
      next: (data) => { this.customers = data; this.customersLoading = false; },
      error: () => { this.customersError = 'Could not load the customers.'; this.customersLoading = false; },
    });
  }

  sortCustomers(field: string): void {
    if (this.customerOrdering === `-${field}`) {
      this.customerOrdering = field;
    } else {
      this.customerOrdering = `-${field}`;
    }
    this.loadCustomers();
  }

  sortIcon(field: string): string {
    if (this.customerOrdering === `-${field}`) return 'fa-sort-down';
    if (this.customerOrdering === field) return 'fa-sort-up';
    return 'fa-sort';
  }

  ariaSort(field: string): string {
    if (this.customerOrdering === `-${field}`) return 'descending';
    return this.customerOrdering === field ? 'ascending' : 'none';
  }

  toggleCustomerOrders(customer: CustomerInsight): void {
    if (this.expandedCustomerId === customer.user_id) {
      this.expandedCustomerId = null;
      this.customerOrders = [];
      return;
    }
    this.expandedCustomerId = customer.user_id;
    this.customersError = '';
    this.customerOrdersLoading = true;
    this.customerOrders = [];
    // Always asked fresh: the Orders tab may be filtered.
    this.customerOrdersSub?.unsubscribe();
    this.customerOrdersSub = this.orderService.adminGetOrders({ search: customer.email }).subscribe({
      next: (data) => {
        this.customerOrders = data.filter(o => o.customer_email === customer.email);
        this.customerOrdersLoading = false;
      },
      error: () => { this.customersError = 'Could not load the orders of this customer.'; this.customerOrdersLoading = false; },
    });
  }

  // ── Logs ───────────────────────────────────────────────────────────────────

  loadLogs(): void {
    this.logsLoading = true;
    this.logsError = '';
    this.logsSub?.unsubscribe();
    this.logsSub = this.orderService.adminGetLogs(this.logFilters).subscribe({
      next: (data) => { this.logs = data; this.logsLoading = false; },
      error: () => { this.logsError = 'Could not load the history.'; this.logsLoading = false; },
    });
  }

  applyLogFilters(): void {
    this.logFilters = {
      status_from: this.logStatusFromFilter || undefined,
      status_to: this.logStatusToFilter || undefined,
      search: this.logSearchInput.trim() || undefined,
      date_from: this.logDateFrom || undefined,
      date_to: this.logDateTo || undefined,
    };
    this.loadLogs();
  }

  clearLogFilters(): void {
    this.logSearchInput = '';
    this.logStatusFromFilter = '';
    this.logStatusToFilter = '';
    this.logDateFrom = '';
    this.logDateTo = '';
    this.logFilters = {};
    this.loadLogs();
  }

  exportLogsCSV(): void {
    this.downloadCSV('order-history',
      ['Order ID', 'Customer Name', 'Email', 'Amount', 'Old status', 'New status', 'Changed By', 'Changed At', 'Note'],
      this.logs.map(log => [
        log.order_id, log.customer_name, log.customer_email, log.total_amount, log.old_status, log.new_status,
        log.changed_by_email || 'System', new Date(log.changed_at).toLocaleString('en-IN'), log.note || '',
      ]));
  }

  // ── Shared helpers ────────────────────────────────────────────────────────

  private downloadCSV(name: string, headers: string[], rows: unknown[][]): void {
    const csv = [headers, ...rows].map(row => row.map(cell => this.csvCell(cell)).join(',')).join('\n');
    const url = URL.createObjectURL(new Blob(['\ufeff' + csv], { type: 'text/csv' })); // the mark keeps accents right in Excel
    const link = document.createElement('a');
    link.href = url;
    link.download = `crumbs-${name}-${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  }

  /** Quotes doubled; text a spreadsheet would run as a formula is kept as text. */
  private csvCell(value: unknown): string {
    const text = String(value).replace(/"/g, '""');
    return `"${/^[=+\-@]/.test(text) ? "'" : ''}${text}"`;
  }

  statusClass(status: string): string {
    const map: Record<string, string> = {
      Pending: 'status-pending',
      Paid: 'status-paid',
      Shipped: 'status-shipped',
      Delivered: 'status-delivered',
      Cancelled: 'status-cancelled',
    };
    return map[status] ?? 'status-pending';
  }

  payName(method: string): string {
    return ({ COD: 'Cash on delivery', NetBanking: 'Net banking' } as Record<string, string>)[method] ?? method;
  }

  round(value: number): number { return Math.round(value || 0); }

  /** Rupees with Indian digit grouping: 1,45,230. */
  inr(value: number | string | null | undefined): string {
    return '₹' + (Number(value) || 0).toLocaleString('en-IN', { maximumFractionDigits: 2 });
  }
}
