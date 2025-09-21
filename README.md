# Review Agent

This browser automation agent can gather reviews from G2, Capterra, TrustRadius, and TrustPilot for any company within a specified date range.

## What it does

The Review Agent uses AI-powered browser automation to:
- Navigate review platforms automatically 
- Search for your company's product pages
- Extract customer reviews with ratings, dates, and reviewer information
- Filter reviews by date range
- Export structured data as JSON

### Installation

1. **Clone and set up the project:**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -U pip
pip install -e .
```

2. **Set up your API key:**
Create a `.env` file in the project root:
```bash
# For OpenAI (default)
OPENAI_API_KEY=your_openai_api_key_here

# Or
ANTHROPIC_API_KEY=your_anthropic_key_here
```

### Basic Usage

Scrape reviews from G2 for a specific company:
```bash
review-agent \
  --company "Notion" \
  --start 2024-01-01 \
  --end 2024-12-31 \
  --source g2 \
  --out reviews/notion_g2_2024.json \
  --headless
```

## Command Line Options

| Option | Required | Description | Example |
|--------|----------|-------------|---------|
| `--company` |  | Company name to search for | `"Notion"` |
| `--start` |  | Start date (YYYY-MM-DD) | `2024-01-01` |
| `--end` |  | End date (YYYY-MM-DD) | `2024-12-31` |
| `--source` |  | Review platform | `g2`, `capterra`, `trustradius`, `trustpilot` |
| `--out` |  | Output JSON file path | `reviews/output.json` |
| `--headless` | | Run browser in background (recommended) | |
| `--model` | | LLM model to use | `gpt-4o-mini` (default) |
| `--provider` | | LLM provider | `openai`, `anthropic`, `groq`, `ollama`, `google` |
| `--max-steps` | | Max automation steps | `20` (default) |

## Examples

**Scrape Slack reviews from multiple platforms:**
```bash
# G2 reviews
review-agent --company "Slack" --start 2024-01-01 --end 2024-12-31 --source g2 --out slack_g2.json --headless

# Capterra reviews  
review-agent --company "Slack" --start 2024-01-01 --end 2024-12-31 --source capterra --out slack_capterra.json --headless

# TrustRadius reviews
review-agent --company "Slack" --start 2024-01-01 --end 2024-12-31 --source trustradius --out slack_trustradius.json --headless
```

**Use different AI providers:**
```bash
# With Anthropic Claude
review-agent --company "Figma" --start 2024-06-01 --end 2024-12-31 --source g2 --out figma.json --provider anthropic --model claude-3-sonnet-20240229 --headless

# With local Ollama (no API key needed)
review-agent --company "Figma" --start 2024-06-01 --end 2024-12-31 --source g2 --out figma.json --provider ollama --model llama2 --headless
```

## Output Format

The tool generates JSON files with this structure:
```json
{
  "company": "Notion",
  "source": "g2", 
  "start_date": "2024-01-01",
  "end_date": "2024-12-31",
  "reviews": [
    {
      "title": "Great tool for team collaboration",
      "review": "We've been using Notion for 6 months and it's transformed how we work...",
      "date": "2024-03-15",
      "reviewer_name": "John D.",
      "rating": 4.5,
      "source": "g2",
      "product": "Notion"
    }
  ]
}
```

## Supported Platforms

- **G2** - Leading B2B software review platform
- **Capterra** - Business software discovery and reviews  
- **TrustRadius** - B2B software reviews and comparisons
- **TrustPilot** - Consumer and business review platform
