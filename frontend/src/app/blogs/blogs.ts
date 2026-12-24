import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { Meta, Title } from '@angular/platform-browser';
import { Header } from '../header/header';
import { Footer } from '../footer/footer';
import { BlogCard } from '../blog-card/blog-card';
import { BLOGS, BLOG_CATEGORIES, Blog } from './blog-data';

@Component({
  selector: 'app-blogs',
  standalone: true,
  imports: [CommonModule, RouterLink, Header, Footer, BlogCard],
  templateUrl: './blogs.html',
  styleUrl: './blogs.css'
})
export class Blogs implements OnInit {

  readonly all: Blog[] = BLOGS;
  readonly categories: string[] = ['All', ...BLOG_CATEGORIES];
  active = 'All';

  constructor(private title: Title, private meta: Meta) { }

  ngOnInit(): void {
    this.title.setTitle('The Crumbs Journal | Stories, Guides & Traditions of Mukhwas');
    this.meta.updateTag({
      name: 'description',
      content: 'Read the stories behind mukhwas: its history, ingredients, health benefits, gifting ideas and how to store it fresh.'
    });
  }

  get filtered(): Blog[] {
    return this.active === 'All' ? this.all : this.all.filter(b => b.category === this.active);
  }

  get featured(): Blog | undefined { return this.filtered[0]; }
  get rest(): Blog[] { return this.filtered.slice(1); }

  count(cat: string): number {
    return cat === 'All' ? this.all.length : this.all.filter(b => b.category === cat).length;
  }

  select(cat: string): void { this.active = cat; }
}
