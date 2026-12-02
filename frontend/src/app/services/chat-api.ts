import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import { ChatMessage, ChatResponse } from '../models/chat';

/**
 * Calls the chat endpoint of the .NET API.
 * The browser talks only to .NET — the Python AI service and the Gemini key stay hidden behind it.
 */
@Injectable({ providedIn: 'root' })
export class ChatApi {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = environment.apiUrl;

  /** POST /api/chat — the whole conversation in, the reply + recommended products out. */
  send(messages: ChatMessage[]): Observable<ChatResponse> {
    return this.http.post<ChatResponse>(`${this.baseUrl}/chat`, { messages });
  }
}
