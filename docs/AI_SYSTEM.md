# AI System

## Implemented today

- Optional OpenRouter provider for transaction categorization.
- Finance insights based on backend-computed aggregates.
- Category suggestions are matched against stored categories and low-confidence suggestions are rejected.
- AI suggestion text is rendered as text, not trusted HTML.
- Finance features work when AI is disabled.

## Not implemented

The cross-domain Personal OS assistant, Hindi/English/Hinglish intent extraction, scoped context retrieval, AI tools, structured memory, proposal inbox, confirmation levels, token budgets, and request rate limits are not implemented. No claim is made that the current finance endpoints provide those capabilities.

## Data boundary

Only the finance question and selected aggregate/sample payload are sent to OpenRouter by the current insight service. Do not place secrets or the whole database in prompts. Configure credentials only in a local environment file; never send them in chat or commit them.
