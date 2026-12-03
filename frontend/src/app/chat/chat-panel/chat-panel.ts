import { Component, ElementRef, afterRenderEffect, inject, signal, viewChild } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';

import { ChatStore, MAX_USER_TEXT_LENGTH } from '../../services/chat-store';

/**
 * The shopping-assistant chat panel (right side of the page).
 * It only shows the state and passes the customer's text on —
 * the conversation itself lives in ChatStore (shared with the product pages).
 */
@Component({
  selector: 'app-chat-panel',
  imports: [FormsModule, RouterLink, MatIconModule],
  templateUrl: './chat-panel.html',
  styleUrl: './chat-panel.scss',
})
export class ChatPanel {
  protected readonly store = inject(ChatStore);
  protected readonly maxLength = MAX_USER_TEXT_LENGTH;

  protected readonly welcome =
    'היי! אני עוזר הקניות. ספרו לי מה אתם מחפשים — סוג מוצר, מידה ותקציב — ואמצא לכם פריטים שיש במלאי.';

  /** What the customer is typing right now (bound to the input with ngModel). */
  protected readonly draft = signal('');

  /** The scrolling messages list — viewChild finds the element marked #messages in the template. */
  private readonly messages = viewChild.required<ElementRef<HTMLElement>>('messages');

  constructor() {
    // Runs after Angular has drawn the screen, every time a signal it reads changes:
    // a new bubble or the "typing" indicator → scroll to the bottom so the newest message is visible.
    afterRenderEffect(() => {
      this.store.entries();
      this.store.isSending();
      const list = this.messages().nativeElement;
      list.scrollTop = list.scrollHeight;
    });
  }

  protected send(): void {
    this.store.send(this.draft());
    this.draft.set('');
  }
}
