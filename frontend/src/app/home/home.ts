import { Component } from '@angular/core';
import { Header } from "../header/header";
import { ProductTemplate } from "../product-template/product-template";
import { HeroPage } from "../hero-page/hero-page";
import { ProductSwiper } from "../product-swiper/product-swiper";
import { Footer } from "../footer/footer";
import { Feedback } from "../feedback/feedback";
import { Category } from "../category/category";
import { Marque } from "../marque/marque";
import { SpeciallyCurated } from "../specially-curated/specially-curated";
import { WhyChooseUs } from "../why-choose-us/why-choose-us";
import { BrandStory } from "../brand-story/brand-story";
import { StatsCounter } from "../stats-counter/stats-counter";
import { InstagramFeed } from "../instagram-feed/instagram-feed";
import { RouterLink } from '@angular/router';
import { BlogCard } from '../blog-card/blog-card';
import { BLOGS } from '../blogs/blog-data';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [CommonModule, RouterLink, BlogCard, Header, ProductTemplate, HeroPage, ProductSwiper, Category, Feedback, Footer, Marque, SpeciallyCurated, WhyChooseUs, BrandStory, StatsCounter, InstagramFeed],
  templateUrl: './home.html',
  styleUrl: './home.css'
})
export class Home {

  /** Three most recent journal stories shown on the home page. */
  latest = BLOGS.slice(0, 3);

}
