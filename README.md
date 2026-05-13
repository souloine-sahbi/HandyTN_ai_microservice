# HandyTN AI Microservice

Python FastAPI service powering three AI features for the HandyTN platform.

---

## Features

| Endpoint | Description |
|---|---|
| `POST /ai/chatbot` | Multilingual home-problem assistant (FR / EN / Tunisian Arabic / Arabizi / Mixed) |
| `POST /ai/review-moderation` | Toxic review detection (keyword filter + Gemini AI) |
| `POST /ai/price-prediction` | Location-aware service price estimator |

---

## Project Structure

```
handytn-ai-service/
├── main.py                        ← FastAPI app entry point
├── gemini_client.py               ← Shared Gemini API client
├── requirements.txt
├── .env.example
├── AiServiceClient.cs             ← C# client for ASP.NET Core backend
├── chatbot/
│   ├── router.py
│   ├── service.py                 ← Gemini prompt + multilingual logic
│   └── schemas.py
├── review_moderation/
│   ├── router.py
│   ├── service.py                 ← Keyword blocklist + Gemini moderation
│   └── schemas.py
└── price_prediction/
    ├── router.py
    ├── service.py                 ← Tunisian geography-aware price logic
    └── schemas.py
```

---

## Setup

### 1. Get a Gemini API Key
Go to https://aistudio.google.com/app/apikey and create a free key.

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env and paste your GEMINI_API_KEY
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the service
```bash
uvicorn main:app --reload --port 8000
```

### 5. Open interactive docs
Visit: http://localhost:8000/docs

---

## API Examples

### Chatbot
```bash
curl -X POST http://localhost:8000/ai/chatbot \
  -H "Content-Type: application/json" \
  -d '{"message": "3andi fuite fel cuisine"}'
```

### Review Moderation
```bash
curl -X POST http://localhost:8000/ai/review-moderation \
  -H "Content-Type: application/json" \
  -d '{"comment": "The artisan was late and the work was sloppy."}'
```

### Price Prediction
```bash
curl -X POST http://localhost:8000/ai/price-prediction \
  -H "Content-Type: application/json" \
  -d '{
    "artisanAddress": "Ariana près de l'\''hôpital",
    "clientAddress": "Lac 2 à côté de Tunisia Mall",
    "basePrice": 50,
    "profession": "Plumber",
    "description": "Kitchen pipe leakage spreading water on the floor",
    "isUrgent": true
  }'
```

---

## .NET Backend Integration

Copy `AiServiceClient.cs` into your ASP.NET Core project.

In `appsettings.json`:
```json
{
  "AiService": {
    "BaseUrl": "http://localhost:8000"
  }
}
```

In `Program.cs`:
```csharp
builder.Services.AddHttpClient<AiServiceClient>();
builder.Services.AddScoped<AiServiceClient>();
```

Inject and use:
```csharp
public class ReviewController : ControllerBase
{
    private readonly AiServiceClient _ai;
    public ReviewController(AiServiceClient ai) => _ai = ai;

    [HttpPost]
    public async Task<IActionResult> SubmitReview([FromBody] string comment)
    {
        var result = await _ai.ModerateReviewAsync(comment);
        if (result?.IsToxic == true)
            return BadRequest("Review contains inappropriate content.");
        // save review to DB...
        return Ok();
    }
}
```
