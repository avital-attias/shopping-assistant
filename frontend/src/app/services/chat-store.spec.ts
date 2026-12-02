import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';

import { ChatStore } from './chat-store';
import { environment } from '../../environments/environment';
import { ChatResponse, RecommendedProduct } from '../models/chat';

const CHAT_URL = `${environment.apiUrl}/chat`;

function product(id: number, name: string): RecommendedProduct {
  return {
    id, name, brand: 'Stride', categoryCode: 'shoes', subCategory: 'נעלי ספורט', gender: 'נשים', color: 'לבן',
    price: 249, salePrice: null, finalPrice: 249, isOnSale: false, sizesInStock: ['38'], stockInRequestedSize: 3,
  };
}

describe('ChatStore', () => {
  let store: ChatStore;
  let http: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    store = TestBed.inject(ChatStore);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('sends the question, shows "typing", then adds the reply and the recommended ids', () => {
    store.send('  נעלי ספורט 38  ');

    expect(store.isSending()).toBe(true);
    const req = http.expectOne(CHAT_URL);
    expect(req.request.method).toBe('POST');
    expect(req.request.body).toEqual({ messages: [{ role: 'user', text: 'נעלי ספורט 38' }] }); // trimmed

    const response: ChatResponse = { reply: 'מצאנו 2 דגמים', recommendedProducts: [product(1, 'א'), product(2, 'ב')] };
    req.flush(response);

    expect(store.isSending()).toBe(false);
    expect(store.entries().map((entry) => entry.role)).toEqual(['user', 'assistant']);
    expect(store.entries()[1].text).toBe('מצאנו 2 דגמים');
    expect([...store.recommendedIds()]).toEqual([1, 2]);
  });

  it('sends the whole conversation every time', () => {
    store.send('אני צריכה מגפיים');
    http.expectOne(CHAT_URL).flush({ reply: 'באיזו מידה?', recommendedProducts: [] });

    store.send('39');
    const req = http.expectOne(CHAT_URL);
    expect(req.request.body.messages).toEqual([
      { role: 'user', text: 'אני צריכה מגפיים' },
      { role: 'assistant', text: 'באיזו מידה?' },
      { role: 'user', text: '39' },
    ]);
    req.flush({ reply: 'יש מגף אחד', recommendedProducts: [] });
  });

  it('ignores empty text and a second message while waiting', () => {
    store.send('   ');
    http.expectNone(CHAT_URL);

    store.send('שלום');
    store.send('עוד הודעה'); // still waiting for the first answer
    http.expectOne(CHAT_URL).flush({ reply: 'היי', recommendedProducts: [] });
    expect(store.entries().length).toBe(2);
  });

  it('shows the server Hebrew message on error, and does not send it back later', () => {
    store.send('שלום');
    http.expectOne(CHAT_URL).flush(
      { detail: 'העוזר עמוס כרגע, נסו שוב בעוד רגע.' },
      { status: 503, statusText: 'Service Unavailable' },
    );

    const errorEntry = store.entries()[1];
    expect(errorEntry.isError).toBe(true);
    expect(errorEntry.text).toBe('העוזר עמוס כרגע, נסו שוב בעוד רגע.');
    expect(store.isSending()).toBe(false);

    store.send('שוב');
    const req = http.expectOne(CHAT_URL);
    expect(req.request.body.messages.map((m: { text: string }) => m.text)).toEqual(['שלום', 'שוב']);
    req.flush({ reply: 'היי', recommendedProducts: [] });
  });

  it('shows a general message when the server is not reachable', () => {
    store.send('שלום');
    http.expectOne(CHAT_URL).error(new ProgressEvent('error')); // network failure, no body
    expect(store.entries()[1].text).toBe('העוזר אינו זמין כרגע, נסו שוב בעוד רגע.');
  });

  it('keeps the recommendations of the last answer that had products', () => {
    store.send('נעלי ספורט');
    http.expectOne(CHAT_URL).flush({ reply: 'יש', recommendedProducts: [product(1, 'א')] });

    store.send('תודה');
    http.expectOne(CHAT_URL).flush({ reply: 'בשמחה', recommendedProducts: [] });

    expect([...store.recommendedIds()]).toEqual([1]); // a thank-you does not clear the highlight
  });
});
