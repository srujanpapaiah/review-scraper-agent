import argparse
import json
import sys
from pathlib import Path

from .agent import ScrapeParams, scrape_reviews


def main() -> int:
	parser = argparse.ArgumentParser(description="Scrape SaaS reviews using browser-use agent")
	parser.add_argument("--company", required=True, help="Company name")
	parser.add_argument("--start", required=True, help="Start date YYYY-MM-DD")
	parser.add_argument("--end", required=True, help="End date YYYY-MM-DD")
	parser.add_argument("--source", required=True, choices=["g2", "capterra", "trustradius", "trustpilot"], help="Review source")
	parser.add_argument("--out", required=True, help="Output JSON path")
	parser.add_argument("--model", default="gpt-4.1-mini")
	parser.add_argument("--provider", default="openai", choices=["openai", "anthropic", "groq", "ollama", "google"]) 
	parser.add_argument("--max-steps", type=int, default=20)
	parser.add_argument("--headless", action="store_true", help="Run browser headless")
	parser.add_argument("--allowed-domains", default=None, help="Comma-separated allowed domains (overrides defaults)")
	parser.add_argument("--test-mode", action="store_true", help="Use ollama for testing without API keys")
	args = parser.parse_args()

	allowed = None
	if args.allowed_domains:
		allowed = [d.strip() for d in args.allowed_domains.split(",") if d.strip()]
		provider = args.provider
		model = args.model

	params = ScrapeParams(
		company=args.company,
		start_date=args.start,
		end_date=args.end,
		source=args.source,
		max_steps=args.max_steps,
		model=model,
		provider=provider,
		headless=args.headless or True,
		allowed_domains=allowed,
	)

	result = scrape_reviews(params)
	out_path = Path(args.out)
	out_path.parent.mkdir(parents=True, exist_ok=True)
	out_path.write_text(json.dumps(result.model_dump(), indent=2), encoding="utf-8")
	print(str(out_path))
	return 0


if __name__ == "__main__":
	sys.exit(main())
