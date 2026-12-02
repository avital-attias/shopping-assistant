import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';

import { ChatPanel } from './chat-panel';
import { environment } from '../../../environments/environment';

const CHAT_URL = `${environment.apiUrl}/chat`;

describe('ChatPanel', () => {
  let fixture: ComponentFixture<ChatPanel>;
  let http: HttpTestingController;
  let page: HTMLElement;

  beforeEach(async () => {
    TestBed.configureTestingModule({
      imports: [ChatPanel],
      providers: [provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    });
    http = TestBed.inject(HttpTestingController);
    fixture = TestBed.createComponent(ChatPanel);
    page = fixture.nativeElement as HTMLElement;
    await fixture.whenStable();
  });

  afterEach(() => http.verify());

  /** Types the text into the input (like a real user) and submits the form. */
  async function typeAndSend(text: string): Promise<void> {
    const input = page.querySelector('input') as HTMLInputElement;
    input.value = text;
    input.dispatchEvent(new Event('input')); // ngModel listens to this event
    await fixture.whenStable();
    page.querySelector('form')!.dispatchEvent(new Event('submit'));
    await fixture.whenStable();
  }

  it('shows the welcome message and a disabled button while the input is empty', () => {
    expect(page.querySelector('.bubble.assistant')?.textContent).toContain('עוזר הקניות');
    expect((page.querySelector('button') as HTMLButtonElement).disabled).toBe(true);
  });

  it('sends the text, shows "typing", then shows the answer with product chips', async () => {
    await typeAndSend('נעלי ספורט 38');

    expect(page.querySelector('.bubble.user')?.textContent).toContain('נעלי ספורט 38');
    expect(page.querySelector('.typing')).not.toBeNull();
    expect((page.querySelector('input') as HTMLInputElement).value).toBe(''); // cleared after sending

    http.expectOne(CHAT_URL).flush({
      reply: 'מצאנו דגם אחד',
      recommendedProducts: [{
        id: 1, name: 'נעל ריצה לייט', brand: 'Stride', categoryCode: 'shoes', subCategory: 'נעלי ספורט',
        gender: 'נשים', color: 'לבן', price: 249, salePrice: null, finalPrice: 249, isOnSale: false,
        sizesInStock: ['38'], stockInRequestedSize: 2,
      }],
    });
    await fixture.whenStable();

    expect(page.querySelector('.typing')).toBeNull();
    const chip = page.querySelector('.chip') as HTMLAnchorElement;
    expect(chip.textContent).toContain('נעל ריצה לייט');
    expect(chip.getAttribute('href')).toBe('/category/shoes');
  });

  it('shows an error bubble when the assistant is busy', async () => {
    await typeAndSend('שלום');
    http.expectOne(CHAT_URL).flush(
      { detail: 'העוזר עמוס כרגע, נסו שוב בעוד רגע.' },
      { status: 503, statusText: 'Service Unavailable' },
    );
    await fixture.whenStable();

    expect(page.querySelector('.bubble.error')?.textContent).toContain('העוזר עמוס כרגע');
  });
});
