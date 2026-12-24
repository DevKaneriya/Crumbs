import { Component, HostListener, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Meta, Title } from '@angular/platform-browser';
import { Header } from '../header/header';
import { Footer } from '../footer/footer';
import { BlogCard } from '../blog-card/blog-card';
import { BLOGS, Blog, BlogBlock } from '../blogs/blog-data';

type RenderBlock = { kind: 'p'; html: string } | { kind: 'ul'; items: string[] };

interface Section {
  id: string;
  emoji: string;
  title: string;
  blocks: RenderBlock[];
}

// Leading emoji in a sub-header becomes a badge instead of inline text.
const EMOJI_LEAD = /^(\p{Extended_Pictographic}(?:\uFE0F|\u200D\p{Extended_Pictographic})*)\s*/u;

@Component({
  selector: 'app-blog-content',
  standalone: true,
  imports: [CommonModule, RouterLink, Header, Footer, BlogCard],
  templateUrl: './blog-content.html',
  styleUrl: './blog-content.css'
})
export class BlogContent implements OnInit {

  blog?: Blog;
  intro: RenderBlock[] = [];
  sections: Section[] = [];
  related: Blog[] = [];
  prev?: Blog;
  next?: Blog;
  activeId = '';
  copied = false;

  constructor(
    private route: ActivatedRoute,
    private title: Title,
    private meta: Meta
  ) { }

  ngOnInit(): void {
    this.route.paramMap.subscribe(params => this.load(params.get('route')));
  }

  private load(slug: string | null): void {
    this.copied = false;
    const index = BLOGS.findIndex(b => b.route === slug);
    this.blog = index >= 0 ? BLOGS[index] : undefined;

    if (!this.blog) {
      this.title.setTitle('Story not found | The Crumbs Journal');
      this.related = BLOGS.slice(0, 3);
      return;
    }

    const blog = this.blog;
    this.title.setTitle(`${blog.title} | The Crumbs Journal`);
    this.meta.updateTag({ name: 'description', content: blog.excerpt });

    this.intro = [];
    this.sections = [];
    blog.parts.forEach((part, i) => {
      const blocks = part.content.map(b => this.toBlock(b));
      if (!part.subHeader) {
        this.intro.push(...blocks);
        return;
      }
      const m = part.subHeader.match(EMOJI_LEAD);
      this.sections.push({
        id: `section-${i}`,
        emoji: m ? m[1] : '',
        title: m ? part.subHeader.slice(m[0].length) : part.subHeader,
        blocks
      });
    });

    this.prev = BLOGS[(index - 1 + BLOGS.length) % BLOGS.length];
    this.next = BLOGS[(index + 1) % BLOGS.length];
    // Same-topic stories first, then the rest.
    this.related = [...BLOGS.filter(b => b !== blog)]
      .sort((a, b) => Number(b.category === blog.category) - Number(a.category === blog.category))
      .slice(0, 3);

    this.activeId = this.sections[0]?.id ?? '';
  }

  private toBlock(b: BlogBlock): RenderBlock {
    return typeof b === 'string' ? { kind: 'p', html: b } : { kind: 'ul', items: b.list };
  }

  /** Highlights the table-of-contents entry for the section currently being read. */
  @HostListener('window:scroll')
  onScroll(): void {
    if (!this.sections.length) return;
    const line = 170; // just below the pinned header
    let current = this.sections[0].id;
    for (const s of this.sections) {
      const el = document.getElementById(s.id);
      if (el && el.getBoundingClientRect().top <= line) current = s.id;
    }
    if (current !== this.activeId) this.activeId = current;
  }

  jump(id: string): void {
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    this.activeId = id;
  }

  async copyLink(): Promise<void> {
    try {
      await navigator.clipboard.writeText(window.location.href);
      this.copied = true;
      setTimeout(() => (this.copied = false), 2200);
    } catch {
      /* clipboard unavailable (insecure context) — silently ignore */
    }
  }
}
