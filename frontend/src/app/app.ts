import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { Header } from './layout/header/header';
import { ChatPanel } from './chat/chat-panel/chat-panel';

/**
 * The root component — the frame of every page:
 * header on top, the current page in the middle, the chat panel on the side.
 */
@Component({
  selector: 'app-root',
  imports: [RouterOutlet, Header, ChatPanel],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App {}
