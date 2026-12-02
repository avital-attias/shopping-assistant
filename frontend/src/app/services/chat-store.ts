import { HttpErrorResponse } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';

import { ChatEntry, ChatMessage } from '../models/chat';
import { ChatApi } from './chat-api';

/** Same limits as the API (ChatRequest in .NET, chat_models.py in Python). */
export const MAX_USER_TEXT_LENGTH = 500;
const MAX_MESSAGES = 20;
const MAX_TEXT_LENGTH = 2000;

const GENERIC_ERROR = 'העוזר אינו זמין כרגע, נסו שוב בעוד רגע.';

/**
 * The state of the chat — one shared instance for the whole app (providedIn: 'root').
 * Both the chat panel and the product pages read it:
 *   - the panel shows the messages and the "typing" indicator
 *   - the product pages highlight the recommended products
 *
 * Signals hold the state: when a signal changes, every template that reads it updates by itself.
 * Only this class changes the signals (they are exposed read-only), like a private setter in C#.
 */
@Injectable({ providedIn: 'root' })
export class ChatStore {
  private readonly api = inject(ChatApi);

  private readonly _entries = signal<ChatEntry[]>([]);
  private readonly _isSending = signal(false);

  /** All the bubbles, oldest first. */
  readonly entries = this._entries.asReadonly();
  /** true while waiting for the assistant's answer. */
  readonly isSending = this._isSending.asReadonly();

  /** The ids recommended in the assistant's LAST answer that had products (a new search replaces the old one). */
  readonly recommendedIds = computed(() => {
    const lastWithProducts = [...this._entries()].reverse().find((entry) => entry.products.length > 0);
    return new Set(lastWithProducts?.products.map((product) => product.id) ?? []);
  });

  /** Adds the customer's message and asks the assistant. Ignores empty text and double sending. */
  send(text: string): void {
    const trimmed = text.trim();
    if (!trimmed || this._isSending()) return;

    this.add({ role: 'user', text: trimmed.slice(0, MAX_USER_TEXT_LENGTH), products: [], isError: false });
    this._isSending.set(true);

    this.api.send(this.history()).subscribe({
      next: (response) => {
        this.add({ role: 'assistant', text: response.reply, products: response.recommendedProducts, isError: false });
        this._isSending.set(false);
      },
      error: (error: HttpErrorResponse) => {
        this.add({ role: 'assistant', text: this.errorMessage(error), products: [], isError: true });
        this._isSending.set(false);
      },
    });
  }

  /** The conversation as the API expects it: no error bubbles, the last 20 messages, texts within the limits. */
  private history(): ChatMessage[] {
    return this._entries()
      .filter((entry) => !entry.isError)
      .slice(-MAX_MESSAGES)
      .map((entry) => ({ role: entry.role, text: entry.text.slice(0, MAX_TEXT_LENGTH) }));
  }

  private add(entry: ChatEntry): void {
    // A new array (not push): signals notice a change only when the value itself is replaced
    this._entries.update((entries) => [...entries, entry]);
  }

  /** The Hebrew message the server sent (ProblemDetails "detail"), or a general one. */
  private errorMessage(error: HttpErrorResponse): string {
    const detail = error.error?.detail;
    return typeof detail === 'string' && detail ? detail : GENERIC_ERROR;
  }
}
