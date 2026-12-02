import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';

/** One link in the top navigation bar. */
interface NavItem {
  label: string;
  link: string;
}

/**
 * The site header: logo + navigation menu.
 * For now the menu is a fixed list; in step 3 it will be loaded from the API (/api/categories).
 */
@Component({
  selector: 'app-header',
  // Every directive the template uses must be imported here (routerLink, routerLinkActive)
  imports: [RouterLink, RouterLinkActive],
  templateUrl: './header.html',
  styleUrl: './header.scss',
})
export class Header {
  // "protected": visible to the template, but not to other classes
  protected readonly navItems: NavItem[] = [
    { label: 'הנעלה', link: '/category/shoes' },
    { label: 'ילדים', link: '/category/kids' },
    { label: 'תינוקות', link: '/category/babies' },
    { label: 'מבצעים', link: '/sale' },
  ];
}
