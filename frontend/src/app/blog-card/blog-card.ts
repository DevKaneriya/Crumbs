import { Component, Input } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Blog } from '../blogs/blog-data';

@Component({
  selector: 'app-blog-card',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './blog-card.html',
  styleUrl: './blog-card.css'
})
export class BlogCard {
  @Input({ required: true }) blog!: Blog;
  /** Large horizontal layout used for the lead story. */
  @Input() featured = false;
}
