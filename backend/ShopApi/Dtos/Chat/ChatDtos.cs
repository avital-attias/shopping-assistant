using System.ComponentModel.DataAnnotations;
using ShopApi.Dtos.Tools;

namespace ShopApi.Dtos.Chat;

/// <summary>One message of the conversation, as the Angular chat panel keeps it.</summary>
/// <param name="Role">"user" (the customer) or "assistant" (an earlier reply of the assistant).</param>
/// <param name="Text">The message text.</param>
public record ChatMessageDto(
    [Required, RegularExpression("^(user|assistant)$")] string Role,
    [Required, StringLength(2000, MinimumLength = 1)] string Text);

/// <summary>
/// The whole conversation so far, oldest first. The assistant remembers nothing
/// between requests, so the browser sends the full history every time.
/// The limits match the Python AI service (it checks them again, with the per-role rules).
/// </summary>
public record ChatRequest(
    [Required, MinLength(1), MaxLength(20)] List<ChatMessageDto> Messages);

/// <summary>The assistant's reply and the products it recommends (real products from the search results).</summary>
public record ChatResponse(
    string Reply,
    List<ProductMatchDto> RecommendedProducts);
