import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';

import { App } from './app';
import { environment } from '../environments/environment';

describe('App', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [
        provideRouter([]), // the header uses routerLink, which needs a router
        provideHttpClient(),
        provideHttpClientTesting(), // the header loads categories — answered by the test
      ],
    }).compileComponents();
  });

  it('should create the app', () => {
    const fixture = TestBed.createComponent(App);
    expect(fixture.componentInstance).toBeTruthy();
  });

  it('should render the header with categories from the API, and the chat panel', async () => {
    const fixture = TestBed.createComponent(App);
    await fixture.whenStable();

    TestBed.inject(HttpTestingController)
      .expectOne(`${environment.apiUrl}/categories`)
      .flush([
        { id: 1, code: 'shoes', name: 'נעלי ילדים', productCount: 17 },
        { id: 2, code: 'kids', name: 'בגדי ילדים', productCount: 17 },
        { id: 3, code: 'babies', name: 'תינוקות', productCount: 16 },
      ]);
    await fixture.whenStable();

    const page = fixture.nativeElement as HTMLElement;
    expect(page.querySelector('.logo')?.textContent).toContain('KidsShop');
    const links = Array.from(page.querySelectorAll('.nav a')).map((a) => a.textContent?.trim());
    expect(links).toEqual(['נעלי ילדים', 'בגדי ילדים', 'תינוקות', 'מבצעים']);
    expect(page.querySelector('.chat .title')?.textContent).toContain('עוזר הקניות');
  });
});
