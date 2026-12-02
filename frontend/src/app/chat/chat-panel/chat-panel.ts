import { Component } from '@angular/core';

/**
 * The shopping-assistant chat panel (right side of the page).
 * Step 2: layout only — sending messages comes in step 6,
 * and real AI answers after the Python service is built.
 */
@Component({
  selector: 'app-chat-panel',
  imports: [],
  templateUrl: './chat-panel.html',
  styleUrl: './chat-panel.scss',
})
export class ChatPanel {
  protected readonly welcome =
    'היי! אני עוזר הקניות. ספרו לי מה אתם מחפשים — סוג מוצר, מידה ותקציב — ואמצא לכם פריטים שיש במלאי.';
}
