/**
 * Chat types — match the chat DTOs in the .NET API (ShopApi/Dtos/Chat).
 */

/** Who wrote a message: the customer or the assistant. */
export type ChatRole = 'user' | 'assistant';

/** One message as it is sent to the API — matches ChatMessageDto. */
export interface ChatMessage {
  role: ChatRole;
  text: string;
}

/** POST /api/chat body — the whole conversation, oldest first. Matches ChatRequest. */
export interface ChatRequest {
  messages: ChatMessage[];
}

/** A recommended product, as the search tool returned it — matches ProductMatchDto. */
export interface RecommendedProduct {
  id: number;
  name: string;
  brand: string;
  categoryCode: string;
  subCategory: string;
  gender: string;
  color: string;
  price: number;
  salePrice: number | null;
  finalPrice: number;
  isOnSale: boolean;
  sizesInStock: string[];
  stockInRequestedSize: number | null;
}

/** POST /api/chat answer — matches ChatResponse. */
export interface ChatResponse {
  reply: string;
  recommendedProducts: RecommendedProduct[];
}

/**
 * One bubble in the chat panel (UI only — not sent as is).
 * An error bubble ("the assistant is busy") is shown, but never sent back to the API.
 */
export interface ChatEntry extends ChatMessage {
  products: RecommendedProduct[];
  isError: boolean;
}
